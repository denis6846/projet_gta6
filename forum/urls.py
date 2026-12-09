from django.urls import path

from . import views

app_name = 'forum'
urlpatterns = [
    # Pages
    path('', views.index, name='index'),
    path('trailers/', views.trailers, name='trailers'),
    path('salon/nouveau/', views.create_room, name='create_room'),
    path('salon/<slug:slug>/', views.room, name='room'),

    # API JSON utilisée par chat.js
    path('api/salon/<slug:slug>/messages/', views.api_messages, name='api_messages'),
    path('api/salon/<slug:slug>/envoyer/', views.api_post_message, name='api_post'),
    path('api/message/<int:message_id>/supprimer/', views.api_delete_message, name='api_delete'),
    path('api/message/<int:message_id>/signaler/', views.api_report_message, name='api_report'),

    # Modération
    path('moderation/', views.moderation, name='moderation'),
    path('moderation/signalement/<int:report_id>/', views.handle_report, name='handle_report'),
    path('moderation/membre/<int:user_id>/', views.sanction_member, name='sanction'),
    path('moderation/membre/<int:user_id>/moderateur/', views.toggle_moderator, name='toggle_moderator'),
    path('moderation/salon/<slug:slug>/verrou/', views.toggle_lock, name='toggle_lock'),
]
