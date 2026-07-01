from django.urls import path

from . import views
from .views import (
    CaibView,DownloadObservationFilelist,study_details_browse,data_access_request,study_details_print,study_details_url,img_details_url,study_details_browse1,study_details_browse_l,thanks,anonymous_feedback)

urlpatterns = [
    path('', views.index.as_view(), name='index'),
    path('home.html', views.index.as_view(), name='index'),
    path('about.html', views.about, name='about'),
    path('manual.html', views.manual, name='manual'),
    path('collaborators.html', views.collaborators, name='collaborators'),
    path('contact.html', views.contact, name='contact'),
    path('datapolicy.html', views.datapolicy, name='datapolicy'),
    path('dashboard/', views.dashboard.as_view(), name='dashboard'),
    path('caib_dashboard/', views.caib_dashboard.as_view(), name='caib_dashboard'),
    path('caib_project-view/<str:pk>/',CaibView.as_view(),name='caib_project_view'),
    path('help.html', views.help, name='help'),
    path('faqs.html', views.faqs, name='faqs'),
    path('news.html', views.news, name='news'),
    path('caib.html', views.caib, name='caib'),
    #path('stats.html', views.stats, name='stats'),
    path('dstats.html', views.download_stats, name='dstats'),# Archive Usage Metrics, world map
    path('gstats.html', views.general_stats, name='gstats'),# Taxonomy / Anatomy Statistics
    path('ustats.html', views.upload_stats, name='ustats'),# Contributors / Usage Rights Statistics
    path('tstats.html', views.technical_stats, name='tstats'),# Technical Details Statistics
    path('studybrowse/', views.browsedata.as_view(), name='studybrowse'),
    path('studybrowse_card/', views.browsedata_card.as_view(), name='studybrowse_card'),
    #path('study_details/<study_id>/', study_details, name='study_details'),
    path('data_access_request/<study_id>/', data_access_request, name='data_access_request'),
    path('download-files-list/<path:folder_name>/', views.DownloadObservationFilelist, name='download_files_list'),
    path('study_details_browse/<study_id>/', study_details_browse, name='study_details_browse'),
    path('study_details_browse1/<study_id>/', study_details_browse1, name='study_details_browse1'),
    path('study_details_print/<study_id>/', study_details_print, name='study_details_print'),
    path('increment-download-count/<str:study_id>/', views.increment_download_count, name='increment_download_count'),
    path('increment-views-count/<str:study_id>/', views.increment_views_count, name='increment_views_count'),

    path('img_details_url/<study_id>/<shared_id>/', views.img_details_url, name='img_details_url'),
    path('study_details_url/<study_id>/<shared_id>/', views.study_details_url, name='study_details_url'),
    path('download/<file_id>/', views.download_file, name='download_file'),
    path('display/<file_id>/', views.openslide_display_image, name='display_img'),
    path('run-shell-script/', views.run_shell_script, name='run_shell_script'),

    path('download_sample_table/<str:study_id>/<str:shared_id>/', views.download_sample_table, name='download_sample_table'),
    path('download_image_table/<str:study_id>/<str:shared_id>/', views.download_image_table, name='download_image_table'),
    path('download_exp_table/<str:study_id>/<str:shared_id>/', views.download_exp_table, name='download_exp_table'),
    path('study_details_browse_l/<study_id>/', study_details_browse_l, name='study_details_browse_l'),
    path('download_sample_details_table/<str:study_id>/', views.download_sample_details_table, name='download_sample_details_table'),
    path('download_exp_details_table/<str:study_id>/', views.download_exp_details_table, name='download_exp_details_table'),
    path('download_image_details_table/<str:study_id>/', views.download_image_details_table, name='download_image_details_table'),
    path('anonymous_feedback/', views.anonymous_feedback, name='anonymous_feedback'),
    path('anonymous_feedback/thanks/', views.thanks, name='anonymous_feedback_thanks'),
]
