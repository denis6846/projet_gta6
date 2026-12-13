from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone

from accounts.models import MODERATORS_GROUP
from .forms import RoomForm
from .models import Category, Message, Report, Room, Trailer


def is_moderator(user):
    return user.is_authenticated and user.profile.is_moderator()


def nb_messages(room):
    return room.messages.count()


def room_name(room):
    return room.name.lower()


# liste des salons par categorie, filtree et triee
def get_categories(search, sort, order):
    categories = []
    for category in Category.objects.order_by('position'):
        rooms = list(category.rooms.filter(name__icontains=search))
        if sort == 'messages':
            rooms.sort(key=nb_messages)
        else:
            rooms.sort(key=room_name)
        if order == 'desc':
            rooms.reverse()
        if len(rooms) > 0:
            categories.append({'category': category, 'rooms': rooms})
    return categories


def index(request):
    context = {
        'categories': get_categories('', 'nom', 'asc'),
        'latest_trailer': Trailer.objects.order_by('position').first(),
        'nb_members': User.objects.count(),
        'nb_messages': Message.objects.count(),
    }
    return render(request, 'forum/index.html', context)


# appelee par salons.js a chaque recherche ou tri
def room_list(request):
    search = request.GET.get('search', '')
    sort = request.GET.get('sort', 'nom')
    order = request.GET.get('order', 'asc')
    return render(request, 'forum/room_list.html', {'categories': get_categories(search, sort, order)})


def trailers(request):
    context = {
        'trailers': Trailer.objects.order_by('position'),
        'trailers_room': Room.objects.filter(name='Trailers').first(),
    }
    return render(request, 'forum/trailers.html', context)


# contexte de la page d'un salon (utilise par room et send_message)
def room_context(request, room, error_message):
    can_post = False
    if request.user.is_authenticated and not request.user.profile.is_muted():
        if not room.is_locked or is_moderator(request.user):
            can_post = True
    return {
        'room': room,
        'rooms': Room.objects.order_by('name'),
        'can_post': can_post,
        'error_message': error_message,
    }


def room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    context = room_context(request, room, '')
    if request.GET.get('signale') == '1':
        context['info_message'] = 'Message signalé.'
    return render(request, 'forum/room.html', context)


@login_required
def create_room(request):
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            room = form.save(commit=False)
            room.created_by = request.user
            room.save()
            return HttpResponseRedirect(reverse('forum:room', args=(room.id,)))
    else:
        form = RoomForm()
    return render(request, 'forum/create_room.html', {'form': form})


# ---- messages

# appelee par chat.js toutes les 2 secondes

def room_messages(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    order = request.GET.get('order', 'old')
    last_messages = list(room.messages.order_by('-created_at')[:50])
    if order == 'old':
        last_messages.reverse()
    context = {
        'last_messages': last_messages,
        'is_modo': is_moderator(request.user),
    }
    return render(request, 'forum/messages.html', context)


def send_message(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    user = request.user
    if request.method != 'POST':
        return HttpResponseRedirect(reverse('forum:room', args=(room.id,)))

    content = request.POST.get('content', '').strip()
    error_message = ''
    if not user.is_authenticated:
        error_message = 'Connecte-toi pour écrire.'
    elif user.profile.is_muted():
        error_message = 'Tu es en sourdine.'
    elif room.is_locked and not is_moderator(user):
        error_message = 'Ce salon est verrouillé.'
    elif content == '' or len(content) > 1000:
        error_message = 'Message vide ou trop long.'

    if error_message != '':
        return render(request, 'forum/room.html', room_context(request, room, error_message))

    message = Message(room=room, author=user, content=content)
    message.save()
    return HttpResponseRedirect(reverse('forum:room', args=(room.id,)))


@login_required
def delete_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    room_url = reverse('forum:room', args=(message.room.id,))
    if request.user != message.author and not is_moderator(request.user):
        return HttpResponseRedirect(room_url)
    if request.method == 'POST':
        message.delete()
        return HttpResponseRedirect(room_url)
    return render(request, 'forum/delete_message.html', {'message': message})


@login_required
def report_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    room_url = reverse('forum:room', args=(message.room.id,))
    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        if reason == '':
            return render(request, 'forum/report_message.html', {
                'message': message,
                'error_message': 'Indique une raison.',
            })
        report = Report(message=message, reporter=request.user, reason=reason[:200])
        report.save()
        return HttpResponseRedirect(room_url + '?signale=1')
    return render(request, 'forum/report_message.html', {'message': message})


# ---- moderation

def moderation(request):
    if not is_moderator(request.user):
        return HttpResponseRedirect(reverse('forum:index'))
    context = {
        'reports': Report.objects.order_by('created_at'),
        'members': User.objects.order_by('username'),
        'rooms': Room.objects.order_by('name'),
    }
    return render(request, 'forum/moderation.html', context)


def handle_report(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    if request.method == 'POST' and is_moderator(request.user):
        if request.POST.get('action') == 'delete':
            report.message.delete()
        else:
            report.delete()
    return HttpResponseRedirect(reverse('forum:moderation'))


def sanction_member(request, user_id):
    member = get_object_or_404(User, id=user_id)
    if request.method == 'POST' and is_moderator(request.user) and not member.is_superuser:
        action = request.POST.get('action')
        if action == 'mute':
            minutes = int(request.POST.get('minutes', 10))
            member.profile.muted_until = timezone.now() + timedelta(minutes=minutes)
            member.profile.save()
        elif action == 'unmute':
            member.profile.muted_until = None
            member.profile.save()
        elif action == 'ban':
            member.is_active = False
            member.save()
        elif action == 'unban':
            member.is_active = True
            member.save()
    return HttpResponseRedirect(reverse('forum:moderation'))


def toggle_moderator(request, user_id):
    member = get_object_or_404(User, id=user_id)
    if request.method == 'POST' and request.user.is_superuser:
        try:
            group = Group.objects.get(name=MODERATORS_GROUP)
        except Group.DoesNotExist:
            group = Group(name=MODERATORS_GROUP)
            group.save()
        if member.profile.is_moderator():
            member.groups.remove(group)
        else:
            member.groups.add(group)
    return HttpResponseRedirect(reverse('forum:moderation'))


def toggle_lock(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == 'POST' and is_moderator(request.user):
        room.is_locked = not room.is_locked
        room.save()
    return HttpResponseRedirect(reverse('forum:room', args=(room.id,)))
