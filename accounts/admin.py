from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Organization, User

admin.site.register(Organization)


@admin.register(User)
class OpenGRCUserAdmin(UserAdmin):
    list_display = ("username", "organization", "role", "is_active")
    fieldsets = (*UserAdmin.fieldsets, ("openGRC", {"fields": ("organization", "role")}))
    add_fieldsets = (*UserAdmin.add_fieldsets, ("openGRC", {"fields": ("organization", "role")}))
