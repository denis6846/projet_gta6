from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone

from accounts.models import MODERATORS_GROUP
from .forms import RoomForm
from .models import Category, Message, Report, Room, Trailer

BANNED_WORDS = ['connard', 'connasse', 'pute', 'salope', 'fdp']


def is_moderator(user):
    return user.is_authenticated and user.profile.is_moderator()


# remplace les gros mots par des etoiles
def censor(text):
    words = text.split(' ')
    for i in range(len(words)):
        if words[i].lower() in BANNED_WORDS:
            words[i] = '*' * len(words[i])
    return ' '.join(words)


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
    search = request.POST.get('search', '')
    sort = request.POST.get('sort', 'nom')
    order = request.POST.get('order', 'asc')
    return render(request, 'forum/room_list.html', {'categories': get_categories(search, sort, order)})


def trailers(request):
    context = {
        'trailers': Trailer.objects.order_by('position'),
        'trailers_room': Room.objects.filter(name='Trailers').first(),
    }
    return render(request, 'forum/trailers.html', context)


def room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    can_post = False
    if request.user.is_authenticated and not request.user.profile.is_muted():
        if not room.is_locked or is_moderator(request.user):
            can_post = True
    context = {
        'room': room,
        'rooms': Room.objects.order_by('name'),
        'can_post': can_post,
    }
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


# ---- appelees par chat.js

def room_messages(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    order = request.POST.get('order', 'old')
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
    content = request.POST.get('content', '').strip()

    if request.method != 'POST':
        return HttpResponse('Erreur.')
    if not user.is_authenticated:
        return HttpResponse('Connecte-toi pour écrire.')
    if user.profile.is_muted():
        return HttpResponse('Tu es en sourdine.')
    if room.is_locked and not is_moderator(user):
        return HttpResponse('Ce salon est verrouillé.')
    if content == '' or len(content) > 1000:
        return HttpResponse('Message vide ou trop long.')

    message = Message(room=room, author=user, content=censor(content))
    message.save()
    return HttpResponse('ok')


def delete_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    if request.method != 'POST':
        return HttpResponse('Erreur.')
    if request.user != message.author and not is_moderator(request.user):
        return HttpResponse('Action interdite.')
    message.delete()
    return HttpResponse('ok')


def report_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    if request.method != 'POST':
        return HttpResponse('Erreur.')
    if not request.user.is_authenticated:
        return HttpResponse('Connecte-toi pour signaler.')
    report = Report(message=message, reporter=request.user, reason=request.POST.get('reason', '')[:200])
    report.save()
    return HttpResponse('ok')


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
