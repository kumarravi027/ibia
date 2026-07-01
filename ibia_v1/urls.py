"""ibia_v1 URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
#from sample2 import views 
from file_upload1 import views 
from intro import views as intro_views
# from users import views
#from crud import views
#from admin import views
from users import views as users_views
from django.contrib.auth import views as auth_views
from ajax_select import urls as ajax_select_urls

from django.conf import settings ## AS
from django.conf.urls.static import static ## AS
path('accounts/', include('django.contrib.auth.urls')),

urlpatterns = [
    #path('', include('polls.urls')),
    path('admin/', admin.site.urls),    
    path('intro/', include('intro.urls')),
    path('', include('intro.urls')),

    path('register/', users_views.register, name='register'),
    #path('register/', users_views.login, name='login'),
    path('activation-sent/', users_views.activation_sent, name='activation_sent'),
    # path('thanks-request/', users_views.thanks_request, name='thanks_request'),
    path('activate/<slug:uidb64>/<slug:token>/', users_views.activate, name='activate'),
    path('reject/<str:uidb64>/<str:token>/', users_views.reject_account, name='reject_account'),
    path('rejection_success/', users_views.rejection_success, name='rejection_success'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    
    path('logout/', auth_views.LogoutView.as_view(template_name='users/logout.html'), name='logout'),
    path('services/', users_views.services, name='services'),
    path('profile/', users_views.profile, name='profile'),
    #path('all_users/', users_views.all_users, name='all_users'),
    path('resend-activation-link/', users_views.resend_activation, name='resend_activation'),
    path('password-change/', auth_views.PasswordChangeView.as_view(template_name='users/password-change.html'), name='password_change'),
    path('password-change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='users/password-change-done.html'), name='password_change_done'),
    path('password-reset/', users_views.password_reset_request,name='password_reset'),
    # path('password-reset/', users_views.password_reset_request.as_view(template_name='users/password-reset.html'),name='password_reset'),
    # path('password-reset/', auth_views.PasswordResetView.as_view(template_name='users/password-reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='users/password-reset-done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='users/password-reset-confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='users/password-reset-complete.html'), name='password_reset_complete'),
    path('<pk>/update/',users_views.profile_update_view,name='profileupdate'),

    path('ajax_select/', include(ajax_select_urls)), #using ajax-select package
    path('file_upload1/', include('file_upload1.urls')), #added path for forum app
    path('session_security/', include('session_security.urls')), #for django-sessions-security
    
    path('api/states/<int:country_id>/', users_views.get_states, name='get_states'),
]

if settings.DEBUG: # AS
    urlpatterns += static(settings.MEDIA_URL,  # AS
                          document_root=settings.MEDIA_ROOT) # AS
