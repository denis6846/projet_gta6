from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from .forms import ProfileForm, SignUpForm
from .models import Profile


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            profile = Profile(user=user)
            profile.save()
            login(request, user)
            return HttpResponseRedirect(reverse('accounts:edit_profile'))
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def profile(request, username):
    member = get_object_or_404(User, username=username)
    return render(request, 'accounts/profile.html', {'member': member})


@login_required
def edit_profile(request):
    error_message = ''
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        avatar = request.FILES.get('avatar')
        # on verifie la photo (format et taille)
        if avatar and not avatar.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            error_message = 'Formats acceptés : JPG, PNG, GIF.'
        elif avatar and avatar.size > 2 * 1024 * 1024:
            error_message = 'Image trop lourde (2 Mo max).'
        elif form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse('accounts:profile', args=(request.user.username,)))
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'accounts/edit_profile.html', {'form': form, 'error_message': error_message})
