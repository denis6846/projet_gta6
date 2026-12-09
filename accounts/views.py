from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm, SignUpForm


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # on connecte directement le nouveau membre
            messages.success(request, 'Bienvenue à Vice City, ' + user.username + ' !')
            return redirect('accounts:edit_profile')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def profile(request, username):
    member = get_object_or_404(User, username=username)
    return render(request, 'accounts/profile.html', {'member': member})


@login_required
def edit_profile(request):
    if request.method == 'POST':
        # request.FILES contient la photo envoyée
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour.')
            return redirect('accounts:profile', username=request.user.username)
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'accounts/edit_profile.html', {'form': form})
