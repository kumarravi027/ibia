from django.contrib import admin
from users.models import Organization, Profile
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

#Register the Organizations Model in the admin site
admin.site.register(Organization)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display=('user','first_name','last_name','email','organization','designation','group')
    list_filter=('group',) #adds an additional filter 
    search_fields=("first_name",) #adds a search field on top of the admin for this model


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'last_login') # Added last_login

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin) #in order to change the display in admin site (not changing the actual model in any way)