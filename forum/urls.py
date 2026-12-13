from django.urls import path
from . import views

app_name = 'forum'
urlpatterns = [
    path('', views.index, name='index'),
    path('salons/', views.room_list, name='room_list'),
    path('trailers/', views.trailers, name='trailers'),
    path('salon/nouveau/', views.create_room, name='create_room'),
    path('salon/<int:room_id>/', views.room, name='room'),
    path('salon/<int:room_id>/messages/', views.room_messages, name='room_messages'),
    path('salon/<int:room_id>/envoyer/', views.send_message, name='send_message'),
    path('message/<int:message_id>/supprimer/', views.delete_message, name='delete_message'),
    path('message/<int:message_id>/signaler/', views.report_message, name='report_message'),
    path('moderation/', views.moderation, name='moderation'),
    path('moderation/signalement/<int:report_id>/', views.handle_report, name='handle_report'),
    path('moderation/membre/<int:user_id>/', views.sanction_member, name='sanction'),
    path('moderation/membre/<int:user_id>/moderateur/', views.toggle_moderator, name='toggle_moderator'),
    path('moderation/salon/<int:room_id>/verrou/', views.toggle_lock, name='toggle_lock'),
]
