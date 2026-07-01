from django.urls import path,re_path
from .views import (
    meta_form, meta_form1, meta_form2,meta_form3,observation_upload,DownloadObservationFile,observation_template_generate,DownloadManual,
    ProjectView,ViewProjectPDF,StudyView,meta_form4,meta_form5,project_display,study_display,run_upload,download_sample_ids,images_stats,download_templates)


urlpatterns=[
    path('', meta_form, name='project_upload'),
    path('project_display', project_display, name='project_display'),
    path('study_display', study_display, name='study_display'),
    path('study_upload', meta_form1, name='study_upload'),
    path('sample_upload', meta_form2, name='sample_upload'),
    path('sample_display', meta_form4, name='sample_display'),
    path('experiment_upload', meta_form3, name='experiment_upload'),
    path('experiment_display', meta_form5, name='experiment_display'),
    path('images_stats', images_stats, name='images_stats'),
    path('download_sample_ids', download_sample_ids, name='download_sample_ids'),
    path('download_templates', download_templates, name='download_templates'),
    #path('export/', export_to_excel, name='export_to_excel'),
    #path('generate-template/',observation_template_generate , name='generate_template'),
    #path('run_upload',observation_upload, name='run_upload'),
    path('run_upload',run_upload, name='run_upload'),
   
    ]
