from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import MODERATORS_GROUP

from .forms import RoomForm
from .models import Category, Message, Report, Room, Trailer


def is_moderator(user):
    """Vrai si l'utilisateur est connecté ET modérateur (ou admin)."""
    return user.is_authenticated and user.profile.is_moderator()


# ------------------------------------------------------------ Pages du site

def index(request):
    context = {
        'categories': Category.objects.all(),
        'latest_trailer': Trailer.objects.first(),
        'nb_members': User.objects.count(),
        'nb_messages': Message.objects.count(),
    }
    return render(request, 'forum/index.html', context)


def trailers(request):
    context = {
        'trailers': Trailer.objects.all(),
        'trailers_room': Room.objects.filter(name='Trailers').first(),
    }
    return render(request, 'forum/trailers.html', context)


def room(request, slug):
    current_room = get_object_or_404(Room, slug=slug)
    # Peut-on écrire ? Il faut être connecté, pas en sourdine,
    # et le salon ne doit pas être verrouillé (sauf pour les modérateurs).
    can_post = False
    if request.user.is_authenticated and not request.user.profile.is_muted():
        can_post = not current_room.is_locked or is_moderator(request.user)
    context = {
        'room': current_room,
        'rooms': Room.objects.all(),
        'can_post': can_post,
    }
    return render(request, 'forum/room.html', context)


@login_required
def create_room(request):
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            new_room = form.save(commit=False)
            new_room.created_by = request.user
            new_room.save()
            return redirect(new_room)
    else:
        form = RoomForm()
    return render(request, 'forum/create_room.html', {'form': form})


# ------------------------------------------------------------ API du chat (JSON)
# Ces vues sont appelées en AJAX par chat.js : elles renvoient du JSON, pas du HTML.

def api_messages(request, slug):
    """Renvoie les 50 derniers messages du salon."""
    current_room = get_object_or_404(Room, slug=slug)
    last_messages = current_room.messages.order_by('-created_at')[:50]
    data = []
    for message in reversed(last_messages):  # du plus ancien au plus récent
        data.append(message.to_dict(request.user))
    return JsonResponse({'messages': data, 'locked': current_room.is_locked})


@require_POST
def api_post_message(request, slug):
    current_room = get_object_or_404(Room, slug=slug)
    user = request.user
    content = request.POST.get('content', '').strip()

    # On vérifie tout côté serveur : le JavaScript peut être modifié par l'utilisateur
    if not user.is_authenticated:
        return JsonResponse({'error': 'Connecte-toi pour écrire.'}, status=401)
    if user.profile.is_muted():
        return JsonResponse({'error': 'Tu es en sourdine.'}, status=403)
    if current_room.is_locked and not is_moderator(user):
        return JsonResponse({'error': 'Ce salon est verrouillé.'}, status=403)
    if content == '' or len(content) > 1000:
        return JsonResponse({'error': 'Message vide ou trop long.'}, status=400)

    Message.objects.create(room=current_room, author=user, content=Message.censor(content))
    return JsonResponse({'ok': True})


@require_POST
def api_delete_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    # Seul l'auteur ou un modérateur peut supprimer
    if request.user != message.author and not is_moderator(request.user):
        return JsonResponse({'error': 'Action interdite.'}, status=403)
    message.delete()
    return JsonResponse({'ok': True})


@require_POST
def api_report_message(request, message_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Connecte-toi pour signaler.'}, status=401)
    message = get_object_or_404(Message, id=message_id)
    reason = request.POST.get('reason', '')[:200]
    Report.objects.create(message=message, reporter=request.user, reason=reason)
    return JsonResponse({'ok': True})


# ------------------------------------------------------------ Modération

def moderation(request):
    if not is_moderator(request.user):
        messages.error(request, 'Page réservée aux modérateurs.')
        return redirect('forum:index')
    context = {
        'reports': Report.objects.all(),
        'members': User.objects.all(),
        'rooms': Room.objects.all(),
    }
    return render(request, 'forum/moderation.html', context)


@require_POST
def handle_report(request, report_id):
    """Signalement traité : on supprime le message, ou on ignore le signalement."""
    if not is_moderator(request.user):
        return redirect('forum:index')
    report = get_object_or_404(Report, id=report_id)
    if request.POST.get('action') == 'delete':
        report.message.delete()  # supprime aussi le signalement (on_delete=CASCADE)
        messages.success(request, 'Message supprimé.')
    else:
        report.delete()
        messages.success(request, 'Signalement ignoré.')
    return redirect('forum:moderation')


@require_POST
def sanction_member(request, user_id):
    """Sourdine, fin de sourdine, bannissement ou débannissement d'un membre."""
    if not is_moderator(request.user):
        return redirect('forum:index')
    member = get_object_or_404(User, id=user_id)
    if member.is_superuser:
        messages.error(request, "On ne peut pas sanctionner l'admin.")
        return redirect('forum:moderation')

    action = request.POST.get('action')
    if action == 'mute':
        minutes = int(request.POST.get('minutes', 10))
        member.profile.muted_until = timezone.now() + timedelta(minutes=minutes)
        member.profile.save()
    elif action == 'unmute':
        member.profile.muted_until = None
        member.profile.save()
    elif action == 'ban':
        member.is_active = False  # un compte inactif ne peut plus se connecter
        member.save()
    elif action == 'unban':
        member.is_active = True
        member.save()
    messages.success(request, 'Action appliquée à ' + member.username + '.')
    return redirect('forum:moderation')


@require_POST
def toggle_moderator(request, user_id):
    """Seul l'admin peut nommer ou retirer un modérateur."""
    if not request.user.is_superuser:
        return redirect('forum:index')
    member = get_object_or_404(User, id=user_id)
    group, created = Group.objects.get_or_create(name=MODERATORS_GROUP)
    if member.profile.is_moderator():
        member.groups.remove(group)
    else:
        member.groups.add(group)
    return redirect('forum:moderation')


@require_POST
def toggle_lock(request, slug):
    """Verrouille ou déverrouille un salon."""
    if not is_moderator(request.user):
        return redirect('forum:index')
    current_room = get_object_or_404(Room, slug=slug)
    current_room.is_locked = not current_room.is_locked
    current_room.save()
    return redirect(current_room)
