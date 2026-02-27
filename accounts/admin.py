from django.contrib import admin
from django.contrib.auth import get_user_model

User = get_user_model()

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('email', 'username','role', 'is_verified', 'is_staff')
    list_filter = ('is_verified', 'role')
    search_fields = ('email', 'username')
