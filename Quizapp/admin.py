from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Quiz, Question, Assignment, Attempt

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'role', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('role',)}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Quiz)
admin.site.register(Question)
admin.site.register(Assignment)
admin.site.register(Attempt)
