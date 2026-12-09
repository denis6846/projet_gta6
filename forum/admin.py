from django.contrib import admin

from .models import Category, Message, Report, Room, Trailer

# Toutes les tables sont modifiables par l'admin dans /admin/
admin.site.register(Category)
admin.site.register(Room)
admin.site.register(Message)
admin.site.register(Report)
admin.site.register(Trailer)
