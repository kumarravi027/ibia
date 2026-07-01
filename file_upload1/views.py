from xml.dom import ValidationErr
from django.db import models
from django.db.models import Q, Count
from django.http import response
from django.http.response import JsonResponse
from django.views.generic.edit import UpdateView
from file_upload1.forms import (
    ProjectForm, StudyForm,CollaboratorsFormSetHelper,CollaboratorsFormSet,CollaboratorsForms,PublicationForm,PublicationFormSet,LinkForm,LinkFormSet,LinkFormSetHelper,SampleForm,ExperimentForm,ObservationForm,SampleExcelUploadForm,ExperimentFormFinal,AdminMasterTableForm,samples_masterForm
    ,experiments_masterForm,InstrumentTypeForm,data_access_requestForm,UserStudyEdit,UserProjectEdit,AdminMasterTableBulkForm,InstrumentTypeBulkForm)


from django.shortcuts import render,redirect,get_object_or_404
from django.core.files.storage import FileSystemStorage
from django.conf import settings
#from django.core.files.storage import FileSystemStorage
from django.contrib.auth.decorators import login_required
from users.models import Profile, Organization, Country
from .models import (
    Collaborators,Publication,Link, Project,Study,share_data,Experiment,Observation,samples_master,research_domain,imaging_types,excel_file_upload_download,samples_common_fields,experiments_master,experiments_common_fields,users_ftp_acc_info,AdminMasterTable,InstrumentType,samples_distinct_fields,experiments_distinct_fields,sample_excel_template_file_record,exp_excel_template_file_record,ibia_form_element_types)
from django.forms import modelformset_factory

from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from datetime import date
from django.views.generic import DetailView, CreateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
#from xhtml2pdf import pisa
from django.views import View
import subprocess
import smtplib
import json
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from io import BytesIO
from django.template.loader import get_template
#from django_sendfile import sendfile
from django.views.decorators.csrf import csrf_exempt
import pandas as pd
import numpy as np
import regex as re
import csv
import io
import os

from django.utils.functional import SimpleLazyObject
from ols_client import EBIClient
from ols_client import Client

import openpyxl
from django.forms import ModelChoiceField
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl import load_workbook
import psycopg2
# importing regex module
import re
from PIL import Image
from django import template
import zipfile
from django.db import IntegrityError
#from django.shortcuts import render_to_response

##### Histopathology Images Viewer Library

import openslide
from openslide import open_slide
from openslide.deepzoom import DeepZoomGenerator
Image.MAX_IMAGE_PIXELS = None
import matplotlib.pyplot as plt
import base64
from io import StringIO
from django.template import engines

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import logging
from pathlib import Path
import pydicom

#### Random URL string libraries

import random
import string
import secrets
import glob

from .tasks import run_shell_script

from pydicom.uid import ImplicitVRLittleEndian # aug 21, 2024

from django.utils import timezone

timezone.activate('Asia/Kolkata')

import xlwt

#### DICOM viewer related

from django.core import signing
from django.http import FileResponse, HttpResponseBadRequest, HttpResponseForbidden

from .forms import ProjectForm, PublicationFormSetHelper
from .models import Project
from django.views.generic import TemplateView
from django.db import connections


def project_create(request):

    if request.method == 'POST':

        form = ProjectForm(request.POST, request.FILES)

        if form.is_valid():

            project = form.save(commit=False)
            project.user = request.user
            project.save()

            publication_formset = PublicationFormSet(
                request.POST,
                instance=project
            )

            if publication_formset.is_valid():
                publication_formset.save()

            return redirect('success_page')

    else:

        form = ProjectForm()

        publication_formset = PublicationFormSet()

    context = {
        'form': form,
        'publication_formset': publication_formset,
    }

    return render(
        request,
        'project.html',
        context
    )

BASE_DIR = Path(__file__).resolve().parent.parent

logger = logging.getLogger(__name__)

email_from = 'ibiasupport@ibdc.rcb.res.in','IBDC Support'

base_url = "http://www.ebi.ac.uk/ols4/api/"
client = Client(base_url)

#### Unique constraint modification
#from django.contrib.postgres.search import SearchQuery

#TraitFormSet= modelformset_factory(model= Trait,form=TraitForms, min_num=1, extra=0) #initializing the formsets for trait and Collaborators
CollaboratorsFormSet = modelformset_factory(model=Collaborators, form=CollaboratorsForms, min_num=1, extra=0)
Collaborators_helper = CollaboratorsFormSetHelper()#initialising the helpers for the above 2 formsets
Link_helper = LinkFormSetHelper()


#trait_helper=TraitFormSetHelper()#the formsethelpers are required for custom layouts and keeping the form_tag as False

@login_required
@csrf_exempt
def meta_form(request):#### Project Form Data Submission
    userid=str(request.user.pk)
    print(userid)
    if request.method=='POST':     
        print('Ck1')   
        if 'project_additional_files' in request.FILES:
            file_nm = request.FILES['project_additional_files'].name
            add_proj_fnm = 'project_additional_files/'+ file_nm
            print(add_proj_fnm)
            if add_proj_fnm:
                test_vl = ''
            else:
                add_proj_fnm = 'N/A'
             # Continue with your code
        else:
            add_proj_fnm = 'N/A'   
    
        s_form = ProjectForm(request.POST, request.FILES)       
                #to prevent the overwritting of preexisting objects queryset is set as none()
        t_form = CollaboratorsFormSet(request.POST, prefix='CollaboratorsForms', queryset=Collaborators.objects.none()) 
        p_form = PublicationFormSet(request.POST,prefix='PublicationForms',queryset=Publication.objects.none()) 
        l_form = LinkFormSet(
    request.POST,
    prefix='LinkForms',
    queryset=Link.objects.none()
)
        
            
         
        
        print(s_form.errors)
        print(t_form.errors)
        #need to write code to process each form in the trait and Collaborators formset
        if (s_form.is_valid() and t_form.is_valid() and p_form.is_valid() and l_form.is_valid()):
            print(s_form.errors)
            print(t_form.errors)
            session_dictionary={} #not in use currently can remove it
            print('Ck2')   
            form_processed=s_form.save(commit=False) #saving an instance of the form for post submission processing        

            #form_processed.user=request.user
            form_processed.user_id=userid# AS            
            # form_processed.project_additional_files = add_proj_fnm 

            new_pk=''
            #saving the project form (need to do this before saving the Collaborators and trait objects)
            try: #incase the there is no project object in the dataset (try won't be executed)
                last_project_id_tabl = Project.objects.all().values('id').order_by('-id')[:1]
                print(last_project_id_tabl.values()[0]['id'])
                last_auto_gen_project_id = last_project_id_tabl.values()[0]['id']
                new_pk = last_auto_gen_project_id + 1000000000 + 1
                #new_pk = 'IBIAP_' + str(project_id_display_pre)
                print(new_pk)
                #new_pk=100000+Project.objects.count()+1
            except:
                new_pk = 1000000000 + 1

            form_processed.project_id=f'IBIAP_{new_pk}'
            form_processed.save()

            #Collaborators forms
            Collaborators_formset_instances=t_form.save(commit=False)
            for i in Collaborators_formset_instances:
                print(i)
                i.project=Project.objects.get(project_id=form_processed.project_id) #saving the FK
                i.save()
                
            Publication_formset_instances=p_form.save(commit=False)
            for pub in Publication_formset_instances:
                pub.project = Project.objects.get(
                    project_id=form_processed.project_id
                )
                pub.save()
            Link_formset_instances = l_form.save(commit=False)
            for link in Link_formset_instances:
                link.project = Project.objects.get(
                     project_id=form_processed.project_id
                )
                link.save()     

            messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Project Data.'+'The Unique Project Accession is : '+"'"+str(form_processed.project_id)+"'") #showing a success message
            return redirect('study_upload') #url of the Step2 generate CSV template 
        else:
            #print('Ck3')   
            print(s_form.errors.as_data())
    else:
          s_form = ProjectForm()

    t_form = CollaboratorsFormSet(
        prefix='CollaboratorsForms',
        queryset=Collaborators.objects.none()
    )

    p_form = PublicationFormSet(
        prefix='PublicationForms',
        queryset=Publication.objects.none()
    )
    
    l_form = LinkFormSet(
        prefix='LinkForms',
        queryset=Link.objects.none()
    )

    Publication_helper = PublicationFormSetHelper()
        #trait_form=TraitFormSet(prefix='TraitForms', queryset=Trait.objects.none())
        #other_form=OtherFieldsForm
    return render(
    request,
    'file_upload1/meta_upload.html',
    {
        'project_form': s_form,

        'Collaborators_form': t_form,
        'Collaborators_helper': Collaborators_helper,

        'Publication_form': p_form,
        'Publication_helper': Publication_helper,
        
        'Link_form': l_form,
        'Link_helper': Link_helper,
    }
)
    
@login_required
@csrf_exempt
def project_display(request):### Project Data Display
    context={}    
    userid=str(request.user.pk)
    print(userid)
    rs_dmn_arr = dict()
    project_data_browse_arr  = Project.objects.all().values('id','project_id', 'Project_Title', 'Thumnail_Image', 'Description', 'funder', 'grant_identifier', 'ethics_statement', 'any_other_information').filter(user_id=userid, db_status='D')
    research_domain_arr  = research_domain.objects.all().values('Research_Domain_ID', 'Research_Domain_Name')
    print(project_data_browse_arr)

    #exp_images_mdcheck_status_arr  = experiments_distinct_fields.objects.all().values('Project_ID', 'image_validation_status').filter(user_id=userid,image_validation_status='Ok').distinct()
    study_data_browse_arr = Study.objects.all().values('project_id').filter(user_id=userid, db_status='D')

    proj_with_ok_ids_arr = []
    for proj_id in study_data_browse_arr:
        proj_id_f = proj_id['project_id'];
        proj_with_ok_ids_arr.append(proj_id_f)

    print(proj_with_ok_ids_arr)


    ##### Research Domain ID, Name Array #########
    for res_dom in research_domain_arr:
        dmn_id = res_dom['Research_Domain_ID']
        dmn_nm = res_dom['Research_Domain_Name']
        rs_dmn_arr[dmn_id] = dmn_nm

    '''
    #im = Image.open('/home/ibdc/ibia/sample.svs')
    img_path = '/home/ibdc/ibia/sample.svs'
    slide=openslide.OpenSlide(img_path)
    print(slide.properties)
    print('slide.dimensions--',slide.dimensions)
        #A (width, height) tuple for level 0 of the slide.
    print('slide.detectformat--',slide.detect_format)
        #detects the format of the given image
    print('slide.level_count--',slide.level_count)
    #Return an Image containing an RGB thumbnail of the slide
    slidenew=slide.get_thumbnail(size=(2000,2000))
    #plt.imshow(slidenew)
    plt.tight_layout()

    buffer = BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()

    graphic = base64.b64encode(image_png)
    graphic = graphic.decode('utf-8')

    #plt.show()
    #img = Image.open(img_path)
    #img.show()
    #slides = openslide.OpenSlide(img_path)
    #dims = slides.level_dimensions[1]
    #img = slides.read_region((0,0), 1, dims)
    #plt.imshow(img)

    context = {'rs_dmn_arr': rs_dmn_arr, 'sample_fields': research_domain_arr, 'project_data_browse': project_data_browse_arr, 'img_str': graphic} 
    '''
    context = {'rs_dmn_arr': rs_dmn_arr, 'sample_fields': research_domain_arr, 'project_data_browse': project_data_browse_arr, 'img_val_status_arr': proj_with_ok_ids_arr} 
    return render (request, 'file_upload1/project_display.html', context)


@login_required
@csrf_exempt
def download_sample_ids(request):### Sample IDs and Sample Identifiers Data Display
    context={}    
    userid=str(request.user.pk)
    print(userid)
    exl_fnm_arr = dict()
    samples_common_fields_arr  = samples_common_fields.objects.all().values('Study_ID').distinct('Study_ID').filter(user_id=userid,db_status='D')
    fld_nms = 'Sample Type ID#Sample ID#Sample Identifier'

    sampl_typ_id_display_arr = {}
    samples_common_fields_all_sampl_typs  = samples_common_fields.objects.all().values('Study_ID','Sample_Type_ID','Sample_Type_ID_Display').filter(user_id=userid,db_status='D')
    for sampl_typ_data in samples_common_fields_all_sampl_typs:
        Sample_Type_ID = sampl_typ_data['Sample_Type_ID']
        Sample_Type_ID_Display = sampl_typ_data['Sample_Type_ID_Display']
        sampl_typ_id_display_arr[Sample_Type_ID] = Sample_Type_ID_Display

    for study_id_arr in samples_common_fields_arr:
        study_id = study_id_arr['Study_ID']
        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="'+ str(study_id) + '.xlsx"'
        ex_fn = str(study_id) + '.xlsx'
        exl_fnm_arr[study_id] = ex_fn
        print('Excel file name: '+ex_fn)
        wb = Workbook()
        ws = wb.active
        ws.title = "Study Accession- " + str(study_id)
                
        ### Print headers in Excel file
        fld_nms_hd = fld_nms.split("#")    
        ws.append(fld_nms_hd) 

        sample_identf_ids_arr = samples_distinct_fields.objects.filter(Study_ID=study_id,db_status='D').values('Sample_Identifier', 'Sample_ID_Display', 'Sample_Type_ID_id').order_by('Sample_ID_Display')
        for sample_identf_ids in sample_identf_ids_arr:
            sample_id = sample_identf_ids['Sample_ID_Display']
            sample_identf = sample_identf_ids['Sample_Identifier']
            Sample_Type_ID_id = sample_identf_ids['Sample_Type_ID_id']
            sampl_typ_id_display = sampl_typ_id_display_arr[Sample_Type_ID_id]
            #print(sample_id,sample_identf)
            ws.append([sampl_typ_id_display,sample_id,sample_identf])

        # Save the workbook to the HttpResponse
        wb.save(response)
        wb.save('media/download_sample_ids/' + ex_fn)

    print(print(exl_fnm_arr))
    
    # ##### Research Domain ID, Name Array #########
    # for res_dom in research_domain_arr:
    #     dmn_id = res_dom['Research_Domain_ID']
    #     dmn_nm = res_dom['Research_Domain_Name']
    #     rs_dmn_arr[dmn_id] = dmn_nm

    #context = {'rs_dmn_arr': rs_dmn_arr, 'sample_fields': research_domain_arr, 'project_data_browse': samples_common_fields_arr} 
    context = {'exl_fnm_arr': exl_fnm_arr, 'sample_ids': samples_common_fields_arr} 
    return render (request, 'file_upload1/download_sample_ids.html', context)

@login_required
@csrf_exempt
def download_templates(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
    context={}    
    userid=str(request.user.pk)
    print(userid)
    gen_excel_files_arr  = excel_file_upload_download.objects.values('study_id', 'sample_type_id', 'excel_file_nm', 'file_status','file_type','file_path','created','modified').filter(user_id=userid,db_status='D')

    context = {'exl_fnm_arr': gen_excel_files_arr}
    return render (request, 'file_upload1/download_templates.html', context)

@login_required
@csrf_exempt
def images_stats(request):### Project Data Display
    context={}    
    userid=str(request.user.pk)
    print(userid)
    rs_dmn_arr = dict()
    org_cnt  = samples_common_fields.objects.values('Project_ID','Organism_Name').annotate(org_count=Count('Organism_Name')).filter(user_id=userid)
    organ_cnt  = samples_common_fields.objects.values('Project_ID','Source_Organ').annotate(organ_count=Count('Source_Organ')).filter(user_id=userid)
    tissue_cnt  = samples_common_fields.objects.values('Project_ID','Source_Tissue').annotate(tissue_count=Count('Source_Tissue')).filter(user_id=userid)
    cell_cnt  = samples_common_fields.objects.values('Project_ID','Source_Cell').annotate(cell_count=Count('Source_Cell')).filter(user_id=userid)
    cell_organelle_cnt  = samples_common_fields.objects.values('Project_ID','Cell_Organelle').annotate(cell_count=Count('Cell_Organelle')).filter(user_id=userid)

    research_domain_arr  = research_domain.objects.all().values('Research_Domain_ID', 'Research_Domain_Name')

    ##### Research Domain ID, Name Array #########
    for res_dom in research_domain_arr:
        dmn_id = res_dom['Research_Domain_ID']
        dmn_nm = res_dom['Research_Domain_Name']
        rs_dmn_arr[dmn_id] = dmn_nm

    context = {'rs_dmn_arr': rs_dmn_arr, 'org_cnt_arr': org_cnt, 'organ_cnt_arr': organ_cnt, 'tissue_cnt_arr': tissue_cnt, 'cell_cnt_arr': cell_cnt} 
    return render (request, 'file_upload1/images_stats.html', context)

@login_required
@csrf_exempt
def data_access_request(request, study_id):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = data_access_requestForm()
    #data_arr = data_access_request.objects.values().all().filter(user_id=userid)
    proj_fields_arr = Project.objects.all().values('project_id','id').filter(user_id=userid,db_status='D')
    context = {'dar_form': s_form, 'proj_fields_arr': proj_fields_arr}
    return render (request, 'file_upload1/data_access_request.html', context)


@login_required
@csrf_exempt
def meta_form1(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = StudyForm()
    proj_fields_arr = Project.objects.all().values('project_id','id').filter(user_id=userid,db_status='D')
    sample_img = samples_master.objects.all().values_list('Imaging_Type_ID', flat=True).distinct()
    #print(sample_img)
    exp_img = experiments_master.objects.all().values_list('Imaging_Type_ID', flat=True).distinct()
    #print(exp_img)
    ins_img = InstrumentType.objects.all().values_list('Imaging_Type_ID', flat=True).distinct()
    #print(ins_img)

    common_values = set(sample_img) & set(exp_img)  & set(ins_img)
    print(common_values)

    img_arr = imaging_types.objects.filter(Imaging_Type_ID__in=common_values).values('Imaging_Type', 'Domain_ID', 'Imaging_Type_ID', 'Imaging_Type_Abbreviation').order_by('Imaging_Type')

    # img_arr = imaging_types.objects.all().values('Imaging_Type', 'Domain_ID', 'Imaging_Type_ID', 'Imaging_Type_Abbreviation').order_by('Imaging_Type')
    context = {'study_form': s_form, 'img_arr': img_arr, 'study_fields': proj_fields_arr,'modality_subtype_choices': Study.MODALITY_SUBTYPE_CHOICES}
    
    if request.method == 'POST':        
        s_form = StudyForm(request.POST, request.FILES)         
        print(s_form.errors)       

        if s_form.errors:
            #print('Hi error')
            #print(s_form.errors)
            form_processed = StudyForm()    
            #messages.add_message(request, messages.ERROR, 'Release Date should not be greater then one year!')
            messages.add_message(request, messages.ERROR, 'An error occurred while processing your request. Please contact the IBIA support team at ibiasupport@ibdc.rcb.res.in, for resolution.')
            #messages.add_message(request, messages.ERROR, s_form.errors)
            return render(request, 'file_upload1/meta_upload1.html', context)
        else:
            form_processed = s_form.save(commit=False)        
            if s_form.is_valid():
            	 # Debugging: Check if the form is valid
            	 print("Form is valid.")            	 
            	 project_id = request.POST["project"]            	 
            	 title = request.POST.get('title','')
            	 summary = request.POST.get('summary','')
            	 keywords = request.POST.get('keywords','')
            	 modality_subtype = request.POST.get('modality_subtype','')
            	 participant = request.POST.get('participant','')
            	 release_date = request.POST.get('release_date','')
            	 print(release_date)
            	 licence_type = request.POST.get('licence_type','')
            	 img_typ_rw = request.POST.get('Imaging_Type_ID','')
            	 print(img_typ_rw)
            	 img_typ_arr1 = img_typ_rw.split("#")
            	 print(img_typ_arr1)
            	 #img_typ_id = 
            	 form_processed.Imaging_Type_ID_id = int(img_typ_arr1[0])
            	 img_abbrev = img_typ_arr1[2]            	 
            	 pid = project_id.split("#")            	 
            	 pid_final = int(pid[0])         

            	 projkt_id_arr = Project.objects.all().values('id','project_id').filter(id=pid_final)
            	 pid_final_dsp = ''
            	 if projkt_id_arr:
            	     pid_final_dsp = projkt_id_arr.values()[0]['project_id']
            	 else:
            	     pid_final_dsp = 'N/A'
            	
            	 new_pk = ''

            	 try:
            	     last_study_id_tabl = Study.objects.all().values('id').order_by('-id')[:1]
            	     print(last_study_id_tabl.values()[0]['id'])
            	     last_auto_gen_study_id = last_study_id_tabl.values()[0]['id']
            	     new_pk = last_auto_gen_study_id + 1000000000 + 1            	     
            	     print(new_pk)            	     
            	     #new_pk = 100000 + Study.objects.count() + 1
            	 except:
            	     new_pk = 1000000000 + 1

            	 form_processed.study_id = f'{img_abbrev}S_{new_pk}'.replace(" ", "_")
            	 form_processed.project_id = pid_final
            	 study_id = f'{img_abbrev}S_{new_pk}'.replace(" ", "_")
            	 
            	 #print(form_processed.Imaging_Type)
            	 form_processed.user_id = userid            	 
            	 form_processed.title = title
            	 form_processed.summary = summary
            	 form_processed.keywords = keywords            	 
            	 form_processed.modality_subtype = modality_subtype
            	 form_processed.participant = participant
            	 form_processed.release_date = release_date
            	 form_processed.licence_type = licence_type
            	 #print(img_typ_id)
            	 #print(form_processed)
            	 #print(s_form.errors) 
            	 form_processed.save()

            	 licence_type_full = ''
            	 if licence_type == 'OA':
            	     licence_type_full = 'Open Access'
            	 elif licence_type == 'MA':
            	     licence_type_full = 'Managed Access'
            	 elif licence_type == 'NA':
            	     licence_type_full = 'No Access'
            	 
            	 #print(f"Generated study_id: {form_processed.study_id}")            	  
            	 #print("Form saved successfully.")

            	 messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Study Data. ' + 'The unique Study Accession is: ' + "'" + str(form_processed.study_id) + "'")

            	 return redirect('sample_upload')            	 

    else:
        form_processed = StudyForm()    
        return render(request, 'file_upload1/meta_upload1.html', context)


@login_required
@csrf_exempt
def study_display(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = StudyForm()
    imaging_types_arr_final = dict()
    study_data_browse_arr  = Study.objects.all().values('id','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date','submitter_status').filter(user_id=userid, db_status='D')
    imaging_types_arr  = imaging_types.objects.all().values('Imaging_Type_ID', 'Imaging_Type')


    #exp_images_mdcheck_status_arr  = experiments_distinct_fields.objects.all().values('Study_ID', 'image_validation_status').filter(user_id=userid,image_validation_status='Ok').distinct()
    study_data_browse_arr2 = Study.objects.all().values('study_id').filter(user_id=userid, db_status='D')
    share_data_arr = share_data.objects.all().values().filter(user_id=userid, db_status='D', user_status='A')

    study_with_activated_stat_arr = []
    for study_id in share_data_arr:
        study_id_active = study_id['Study_ID']
        study_with_activated_stat_arr.append(study_id_active)

    study_with_ok_ids_arr = []
    for study_id in study_data_browse_arr2:
        study_id_f = study_id['study_id'];
        study_with_ok_ids_arr.append(study_id_f)

    #print(study_with_ok_ids_arr)

    ##### Research Imaging Type ID, Imaging Name #########
    for img_tp in imaging_types_arr:
        img_id = img_tp['Imaging_Type_ID']
        img_nm = img_tp['Imaging_Type']
        imaging_types_arr_final[img_id] = img_nm

    context = {'imaging_types_arr': imaging_types_arr_final, 'imaging_types': imaging_types_arr, 'study_data_browse': study_data_browse_arr, 'img_val_status_arr': study_with_ok_ids_arr, 'study_with_activated_stat_arr': study_with_activated_stat_arr} 
    return render (request, 'file_upload1/study_display.html', context)

@login_required
@csrf_exempt
def endorse_submission(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = StudyForm()
    imaging_types_arr_final = dict()
    study_data_browse_arr  = Study.objects.all().values('id','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date', 'submitter_status').filter(user_id=userid,db_status='D')
    imaging_types_arr  = imaging_types.objects.all().values('Imaging_Type_ID', 'Imaging_Type')

    exp_images_mdcheck_status_arr  = experiments_distinct_fields.objects.all().values('Study_ID', 'image_validation_status').filter(user_id=userid,db_status='D').distinct()

    ##########################################################################################
    ### Code to confirm entry in both samples_distinct_fields and experiments_distinct_fields
    ##########################################################################################

    samples_distinct_data_arr = samples_distinct_fields.objects.all().values('Study_ID','Sample_ID_Display','Sample_Identifier').filter(user_id=userid,db_status='D')
    experiments_distinct_data_arr = experiments_distinct_fields.objects.all().values('Study_ID','Sample_ID','Sample_Identifier').filter(user_id=userid,db_status='D',image_validation_status='Ok')
    study_data_arr = Study.objects.all().values('study_id').filter(user_id=userid,db_status='D')

    study_dict = {}
    samples_dict = {}
    experiments_dict = {}

    study_ids_samples = {}
    study_ids_experiments = {}
    
    for stdy_id in study_data_arr:
        std_id = stdy_id['study_id']
        if std_id not in study_dict:
            study_dict[std_id] = ''
        study_dict[std_id] = std_id

    for smpl in samples_distinct_data_arr:
        #print(smpl['Study_ID'])
        std_id = smpl['Study_ID']
        si_nm = smpl['Sample_Identifier']
        smpl_idd = smpl['Sample_ID_Display']
        k_smpl = std_id + '#' + smpl_idd + '#' + si_nm
        if k_smpl not in samples_dict:
            samples_dict[k_smpl] = ''
        if std_id not in study_ids_samples:
            study_ids_samples[std_id] = ''

        study_ids_samples[std_id] = std_id
        samples_dict[k_smpl] = std_id

    for experimen in experiments_distinct_data_arr:
        std_id = experimen['Study_ID']
        si_nm = experimen['Sample_Identifier']
        smpl_idd = experimen['Sample_ID']
        k_smpl = std_id + '#' + smpl_idd + '#' + si_nm
        if k_smpl not in experiments_dict:
            experiments_dict[k_smpl] = ''
        if std_id not in study_ids_experiments:
            study_ids_experiments[std_id] = ''

        study_ids_experiments[std_id] = std_id
        experiments_dict[k_smpl] = std_id

        #print(samples_dict)
        #print(experiments_dict)

    incomplete_entry = []
    for ky in samples_dict.keys():
        if not ky in experiments_dict.keys():
            incomplete_study = samples_dict[ky]
            incomplete_entry.append(incomplete_study)

    #print(incomplete_entry)

    for s_ky in study_dict.keys():
        if not s_ky in study_ids_samples.keys():
            incomplete_study = study_dict[s_ky]
            incomplete_entry.append(incomplete_study)
        elif not s_ky in study_ids_experiments.keys():
            incomplete_study = study_dict[s_ky]
            incomplete_entry.append(incomplete_study)

    #print(incomplete_entry)

    x = np.array(incomplete_entry)
    #print(np.unique(x))
    incomplete_entry_unique = np.unique(x)

    #print(incomplete_entry_unique)

    study_with_ok_ids_arr = []
    study_with_validation_status_arr = {}
    for study_id in exp_images_mdcheck_status_arr:
        study_id_f = study_id['Study_ID'];
        validation_status = study_id['image_validation_status'];
        #print(study_id_f,validation_status)
        if study_id_f not in study_with_validation_status_arr:
            study_with_validation_status_arr[study_id_f] = ''

        study_with_validation_status_arr[study_id_f] += validation_status
        study_with_ok_ids_arr.append(study_id_f)

    #print(study_with_ok_ids_arr)
    #print(study_with_validation_status_arr)

    ##### Research Imaging Type ID, Imaging Name #########
    for img_tp in imaging_types_arr:
        img_id = img_tp['Imaging_Type_ID']
        img_nm = img_tp['Imaging_Type']
        imaging_types_arr_final[img_id] = img_nm

    context = {'imaging_types_arr': imaging_types_arr_final, 'imaging_types': imaging_types_arr, 'study_data_browse': study_data_browse_arr, 'img_val_status_arr': study_with_ok_ids_arr, 'incomplete_entry_unique': incomplete_entry_unique}
    return render (request, 'file_upload1/endorse_submission.html', context)

@login_required
@csrf_exempt
def data_upload_stat(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = StudyForm()
    imaging_types_arr_final = dict()
    study_data_browse_arr  = Study.objects.select_related('project').all().filter(user_id=userid,db_status='D')
    
    study_samples_arr = samples_distinct_fields.objects.values('Study_ID').annotate(samples_count=Count('Sample_ID')).order_by('Study_ID').filter(user_id=userid,db_status='D')
    study_samples_arr_uni = samples_distinct_fields.objects.values('Study_ID').order_by('Study_ID').filter(user_id=userid,db_status='D').distinct()
    study_experiments_arr = experiments_distinct_fields.objects.values('Study_ID').annotate(exp_count=Count('Experiment_ID')).order_by('Study_ID').filter(user_id=userid,db_status='D')
    study_experiments_arr_uni = experiments_distinct_fields.objects.values('Study_ID').order_by('Study_ID').filter(user_id=userid,db_status='D').distinct()
    total_images_experiments_arr = experiments_distinct_fields.objects.values('Study_ID','image_validation_status').annotate(images_validation_stat=Count('image_validation_status')).order_by('Study_ID').filter(user_id=userid,db_status='D')
    total_images_experiments_arr_uni = experiments_distinct_fields.objects.values('Study_ID').order_by('Study_ID').filter(user_id=userid,db_status='D').distinct()

    #print(study_samples_arr)
    #print(total_images_experiments_arr)

    study_samples_arr_unique = []
    study_exp_arr_unique = []
    study_tot_img_arr_unique = []

    if len(study_samples_arr_uni) >= 1:
        for stdy_id in study_samples_arr_uni:
            sid = stdy_id['Study_ID']
            study_samples_arr_unique.append(sid)

    if len(study_experiments_arr_uni) >= 1:
        for stdy_id in study_experiments_arr_uni:
            sid = stdy_id['Study_ID']
            study_exp_arr_unique.append(sid)

    if len(total_images_experiments_arr_uni) >= 1:
        for stdy_id in total_images_experiments_arr_uni:
            sid = stdy_id['Study_ID']
            study_tot_img_arr_unique.append(sid)

    #print(study_samples_arr_unique)

    imaging_types_arr  = imaging_types.objects.all().values('Imaging_Type_ID', 'Imaging_Type')

    exp_images_mdcheck_status_arr  = experiments_distinct_fields.objects.all().values('Study_ID', 'image_validation_status').filter(user_id=userid,db_status='D').distinct()

    study_with_ok_ids_arr = []
    study_with_validation_status_arr = {}
    for study_id in exp_images_mdcheck_status_arr:
        study_id_f = study_id['Study_ID'];
        validation_status = study_id['image_validation_status'];
        print(study_id_f,validation_status)
        if study_id_f not in study_with_validation_status_arr:
            study_with_validation_status_arr[study_id_f] = ''

        study_with_validation_status_arr[study_id_f] += validation_status
        study_with_ok_ids_arr.append(study_id_f)

    #print(study_with_ok_ids_arr)
    #print(study_with_validation_status_arr)

    ##### Research Imaging Type ID, Imaging Name #########
    for img_tp in imaging_types_arr:
        img_id = img_tp['Imaging_Type_ID']
        img_nm = img_tp['Imaging_Type']
        imaging_types_arr_final[img_id] = img_nm

    context = {'imaging_types_arr': imaging_types_arr_final, 'imaging_types': imaging_types_arr, 'study_data_browse': study_data_browse_arr, 'img_val_status_arr': study_with_ok_ids_arr, 'study_samples_arr': study_samples_arr, 'study_samples_arr_unique': study_samples_arr_unique,'study_experiments_arr': study_experiments_arr, 'total_images_experiments_arr': total_images_experiments_arr, 'study_exp_arr_unique': study_exp_arr_unique, 'study_tot_img_arr_unique': study_tot_img_arr_unique}
    return render (request, 'file_upload1/data_upload_stat.html', context)

@login_required
def submission_update(request, pk):### Submit the Study Finally and Inform all authors / collaborators through email...
    context = {}
    userid=str(request.user.pk)
    print("pk",pk)
    study = Study.objects.get(id=pk)
    
    study_data_arr = Study.objects.all().values().filter(id=pk)
    participant = study_data_arr[0]['participant']
    summary = study_data_arr[0]['summary']
    keywords = study_data_arr[0]['keywords']

    study.submitter_status = 'S'
    study.save()
    proj_id = study.project_id
    study_id = study.study_id
    title = study.title
    licence_type = study.licence_type
    release_date = study.release_date
    release_date = release_date.strftime('%Y-%m-%d')

    licence_type_full = ''
    if licence_type == 'OA':
        licence_type_full = 'Open Access'
    elif licence_type == 'MA':
        licence_type_full = 'Managed Access'
    elif licence_type == 'NA':
        licence_type_full = 'No Access'

    print(proj_id)
    proj_arr = Project.objects.all().values('id','project_id').filter(user_id=userid,id=proj_id,db_status='D')
    print(proj_arr)
    pid_final = proj_arr[0]['project_id']
    pid_pk = proj_arr[0]['id']

    collaborators_arr = Collaborators.objects.all().values('title','first_name','middle_name','last_name','email','project_id').order_by('id').filter(project_id=proj_id,db_status='D')
    for collaborator in collaborators_arr:
        print(collaborator['title'])
        print(collaborator['first_name'])
        print(collaborator['middle_name'])
        print(collaborator['last_name'])
        name = str()
        if collaborator['middle_name'] != '':
            name = collaborator['title'] + ' ' + collaborator['first_name'] + ' ' + collaborator['middle_name'] + ' ' + collaborator['last_name']
        else:
            name = collaborator['title'] + ' ' + collaborator['first_name'] + ' ' + collaborator['last_name']

        if collaborator['email'] != '' or collaborator['email'] != 'N/A':##### To be done dynamic collaborator email id
            email_to = collaborator['email']

            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
            # print("email")
            username = SimpleLazyObject(request.user)
            #email_to=request.user.email
            #email_to = 'arun.sharma@ibdc.rcb.res.in'
            email_from = 'ibiasupport@ibdc.rcb.res.in'
            email_from = str(email_from)
            print(email_to)
            print(type("From: IBDC Support <"))
            print(type(email_from))
            print(type(""">"""))
            #additional_recipients = ['mayuri.jain@ibdc.rcb.res.in', 'arun.sharma@ibdc.rcb.res.in']  # Add your additional recipients here
            additional_recipients = ['ibiasupport@ibdc.rcb.res.in']  # Add your additional recipients here
            # Combine the primary recipient and additional recipients
            all_recipients = [email_to] + additional_recipients
            message = MIMEMultipart()
            message['From'] = 'IBDC Support <ibiasupport@ibdc.rcb.res.in>'
            message['To'] = ', '.join(all_recipients)  # Add additional recipients
            message['Subject'] = f"""IBIA Study Submission Confirmation: Study Accession: {study_id}"""

            body = f"""<br/>
            Dear """+name+""",
            <br/>
            <p>This is an automatically generated email to confirm the successful submission of a Study on IBIA.</p>

            <p>Finally, submitted study passes through various quality, suitability, and integrity checks of IBIA to match the archive standards. Thus, the decision on a finally submitted study (approval/rejection) is made within seven working days by the IBIA review committee. After the decision, an approved study will be available in the IBIA's "Study Browse" list and an email will be sent immediately to the submitters about the review decision (approval/rejection) for the study.</p>

            <p>The summarized submission details are as given below:</p>

            <p><b>Project Accession:</b> """+pid_final+"""</p>
            <p><b>Study Accession:</b> """+study_id+"""</p>
            <p><b>Study Title:</b> """+title+"""</p>
            <p><b>Release Date:</b> """+release_date+"""</p>
            <p><b>Access Licence Type:</b> """+licence_type_full+"""</p>

            <p>To see more details, please follow the link: https://ibdc.dbt.gov.in/ibia/file_upload1/project-view/"""+str(pid_pk)+"""</p>

            <p>For any further assistance kindly contact us at: ibiasupport@ibdc.rcb.res.in</p>
            <p>Regards</p>
            <p>Team IBIA</p>
            <p>Indian Biological Data Centre </p>
            """

            message.attach(MIMEText(body, 'html'))

            print(message)
            smtpserver.sendmail('ibiasupport@ibdc.rcb.res.in', all_recipients, message.as_string())
            smtpserver.close()
            print("Mail sent")

    #### Email to inform Data Curator about a new study final submission so that decision can be made 
    smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
    smtpserver.ehlo()
    smtpserver.starttls()
    smtpserver.ehlo()
    smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
    # print("email")
    username = SimpleLazyObject(request.user)
    #email_to=request.user.email
    email_to = 'ibiasupport@ibdc.rcb.res.in'
    email_from = 'ibiasupport@ibdc.rcb.res.in'
    email_from = str(email_from)
    print(email_to)
    print(type("From: IBDC Support <"))
    print(type(email_from))
    print(type(""">"""))
    additional_recipients = ['mayuri.jain@ibdc.rcb.res.in', 'ibiasupport@ibdc.rcb.res.in']  # Add your additional recipients here
    # Combine the primary recipient and additional recipients
    all_recipients = [email_to] + additional_recipients
    message = MIMEMultipart()
    message['From'] = 'IBDC Support <ibiasupport@ibdc.rcb.res.in>'
    message['To'] = ', '.join(all_recipients)  # Add additional recipients
    message['Subject'] = f"""Please Review a New Study submitted on IBIA with accession: {study_id}"""
           
    body = f"""<br/>
    Dear IBIA Review Committee Member,
    <br/>
    <p>This is an automatically generated email.</p>
    <p>A new study has been submitted on IBIA with Study Accession: {study_id}</p>
    <p>Please Signin at IBIA website URL: https://ibdc.dbt.gov.in/ibia/file_upload1/review_decision), to approve/reject the submission.</p>

    <p>The submission details are as given below:</p>
    <p><b>IBIA Project Accession:</b> """+pid_final+"""</p>
    <p><b>Study Accession:</b> """+study_id+"""</p>
    <p><b>Study Title:</b> """+title+"""</p>
    <p><b>Number of Participants/Specimens:</b> """+participant+"""</p>
    <p><b>Summary:</b> """+summary+"""</p>
    <p><b>Keywords:</b> """+keywords+"""</p>
    <p><b>Release Date:</b> """+release_date+"""</p>
    <p><b>Access Licence Type:</b> """+licence_type_full+"""</p>

    <p><b>To take a decision about approval or refusal</b>, please follow the link: https://ibdc.dbt.gov.in/ibia/file_upload1/review_decision</p>

    <p>For any further assistance kindly contact us at: ibiasupport@ibdc.rcb.res.in</p>
    <p>Regards</p>
    <p>Team IBIA</p>
    <p>Indian Biological Data Centre </p>
    """

    message.attach(MIMEText(body, 'html'))

    print(message)
    smtpserver.sendmail('ibiasupport@ibdc.rcb.res.in', all_recipients, message.as_string())
    smtpserver.close()
    print("Mail sent")

    return redirect('endorse_submission')

#@login_required
# @csrf_exempt
# def crop_search(request):
#     crop_name = request.GET.get('crop_name', '')
#     url = f"https://www.ebi.ac.uk/ena/taxonomy/rest/scientific-name/{crop_name}"
    
#     try:
#         response = requests.get(url)
#         data = response.json()
#         print (data)
#         if data:
#             if isinstance(data, list) and len(data) > 0 and 'taxId' in data[0] :
#                 tax_id = data[0]['taxId']
                
#                 #scintificname=data[0]['scientificName']
#                 return render(request, 'file_upload1/meta_upload2.html', {'tax_id': tax_id})
#         return render(request, 'file_upload1/meta_upload2.html', {'message': 'Not Found'})
#     except requests.exceptions.RequestException as e:
#         return render(request, 'file_upload1/meta_upload2.html', {'message': 'Something went wrong'})

@login_required
@csrf_exempt
def meta_form2(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = SampleForm()
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title').filter(user_id=userid, submitter_status='NS', db_status='D')
    sample_type_id_arr = samples_common_fields.objects.all().values('Project_ID','Study_ID','Sample_Type_ID','Sample_Type_ID_Display').filter(user_id=userid)
    sample_fields_arr  = samples_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_Name').filter(db_status='D')
    context = {'db_data': stud_arr, 'sample_fields': sample_fields_arr, 'sample_type_id_arr': sample_type_id_arr}        

    ### Code to generate sample excel template file (based on users choice selection)
    if request.method=='POST' and 'generate_template' in request.POST:
        s_form = SampleForm(request.POST)         
        print(s_form.errors)       
        form_processed = s_form.save(commit=False)         

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("Form Valid, OK")            
            study_id_rw = request.POST["study_id"]  
            sampl_type_id_display = request.POST["sample_type_id"]  
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            proj_rw = study_id_arr[0]
            proj_arr = Project.objects.get(id=proj_rw)         
            img_id_final = study_id_arr[2]
            #print(img_id_final)
            #print(proj_arr.project_id)
            project_id = proj_arr.project_id
            print('Project ID: ' + project_id)
            
            common_fields_arr = samples_master.objects.filter(Imaging_Type_ID='54').values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_ID').values().filter(db_status='D')
            imaging_type_sp_fields = request.POST.getlist('imaging_type_sp_fields','')

            img_sp_fields_arr = samples_master.objects.filter(Imaging_Type_ID=img_id_final).values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').filter(db_status='D')

            #print(study_id_arr)
            print('Study ID: ' + study_id_final)
            #print(common_fields_arr)
            sampl_typ_abbrev = ''

           ########################################### Sample Type Registration to generate unique Sample Type ID ########### 

            if request.POST["sample_type_id"] == '':### Code to generate new Sample Type ID

                stdy_id_arr11 = study_id_final.split("S_")###### Prepared Sample ID to Display
                print(stdy_id_arr11[0])
                sampl_typ_abbrev = stdy_id_arr11[0]

                try:
                    last_sample_type_id_tabl = samples_common_fields.objects.all().values('Sample_Type_ID').order_by('-Sample_Type_ID')[:1]
                    print(last_sample_type_id_tabl.values()[0]['Sample_Type_ID'])
                    last_auto_gen_smpl_type_id = last_sample_type_id_tabl.values()[0]['Sample_Type_ID']
                    print(last_auto_gen_smpl_type_id)
                    sampl_type_id_display_pre = last_auto_gen_smpl_type_id + 10000000000 + 1
                    sampl_type_id_display = sampl_typ_abbrev + 'SMT_' + str(sampl_type_id_display_pre)
                    print('Chk STM: '+sampl_type_id_display)
                except:
                    sampl_type_id_display_pre = 10000000000 + 1
                    sampl_type_id_display = sampl_typ_abbrev + 'SMT_' + str(sampl_type_id_display_pre)
                    print(sampl_type_id_display)

                Organism_Name = request.POST.getlist('organism_name[]')
                Organism_Name = str(Organism_Name[0]).strip()
                Taxon_ID = request.POST.getlist('taxon_id[]')
                Taxon_ID = str(Taxon_ID[0]).strip()
                Source_Organ = request.POST.getlist('source_organ[]')
                Source_Organ = str(Source_Organ[0]).strip()
                Laterality = request.POST.getlist('laterality[]')
                Laterality = str(Laterality[0]).strip()
                Source_Tissue = request.POST.getlist('source_tissue[]')
                Source_Tissue = str(Source_Tissue[0]).strip()
                Source_Cell = request.POST.getlist('cell_line[]')
                Source_Cell = str(Source_Cell[0]).strip()
                Cell_Organelle = request.POST.getlist('cell_organelle[]')
                Cell_Organelle = str(Cell_Organelle[0]).strip()

                ###### Insertion of common fields data in "samples_common_fields" table of PostgreSQL to generate unique Sample Type ID ###########
                    
                sampl_type_id_display_arr = samples_common_fields.objects.all().values('Sample_Type_ID_Display').filter(Project_ID=project_id, Study_ID=study_id_final, Taxon_ID=Taxon_ID, Organism_Name=Organism_Name, Source_Organ=Source_Organ, Laterality=Laterality, Source_Tissue=Source_Tissue, Source_Cell=Source_Cell, Cell_Organelle=Cell_Organelle, user_id=userid)

                if len(sampl_type_id_display_arr) == 1:
                    sampl_type_id_display = sampl_type_id_display_arr.values()[0]['Sample_Type_ID_Display']
                else:
                    samples_common_fields.objects.create(Project_ID=project_id, Study_ID=study_id_final, Sample_Type_ID_Display=sampl_type_id_display, Taxon_ID=Taxon_ID, Organism_Name=Organism_Name, Source_Organ=Source_Organ, Laterality=Laterality, Source_Tissue=Source_Tissue, Source_Cell=Source_Cell, Cell_Organelle=Cell_Organelle, user_id=userid)

            else:
                sampl_type_id_display_raw = request.POST["sample_type_id"]
                sampl_type_id_display_raw_arr = sampl_type_id_display_raw.split("#")
                sampl_type_id_display_pk_vl = sampl_type_id_display_raw_arr[2]
                sampl_type_id_display_arr = samples_common_fields.objects.all().values('Sample_Type_ID_Display').filter(Sample_Type_ID=sampl_type_id_display_pk_vl, user_id=userid)
                sampl_type_id_display = sampl_type_id_display_arr.values()[0]['Sample_Type_ID_Display']


            Number_of_Images = request.POST.getlist('images_num[]')
            if Number_of_Images[0] == '':
                Number_of_Images = int(Number_of_Images[1])

            user_id = userid            

            fld_ids = "SMT"
            fld_nms = 'Sample Type ID'
            info_lvl = "1"
            mn_stat = "1"
            for c in common_fields_arr:
                #print(str(c['Field_ID']) + c['Field_Name'])
                fld_ids = str(fld_ids) + '#' + str(c['Field_ID'])
                fld_nms = fld_nms + '#' + str(c['Field_Name']) + '*'
                info_lvl = info_lvl + '#' + str(c['Information_Level'])
                mn_stat = mn_stat + '#' + str(c['Mandatory_Status'])

            fld_id_nm_arr = {}
            for c1 in img_sp_fields_arr:
                #print(str(c1['Field_ID']) + c1['Field_Name'])
                if c1['Mandatory_Status'] == 2:## For non-mandatory
                    fid = c1['Field_ID']
                    fnm = c1['Field_Name']
                    fld_id_nm_arr[fid] = fnm
                elif c1['Mandatory_Status'] == 1:## For mandatory fields
                    fld_ids = str(fld_ids) + '#' + str(c1['Field_ID'])
                    fld_nms = fld_nms + '#' + str(c1['Field_Name']) + '*'                
                    info_lvl = info_lvl + '#' + str(c1['Information_Level'])
                    mn_stat = mn_stat + '#' + str(c1['Mandatory_Status'])            
            
            imaging_type_sp_fields = list(filter(str.strip, imaging_type_sp_fields))
            print(imaging_type_sp_fields)
            print(len(imaging_type_sp_fields))
            #print(fld_id_nm_arr)

            if len(imaging_type_sp_fields) >= 1:
                for itsf in imaging_type_sp_fields:
                    #print(itsf)
                    itsf_arr = itsf.split('#')
                    filid = int(itsf_arr[0])
                    fld_n = fld_id_nm_arr[filid]
                    fld_nms = fld_nms + '#' + fld_n
                    fld_ids = fld_ids + '#' + str(itsf_arr[0])
                    info_lvl = info_lvl + '#' + str(itsf_arr[1])
                    mn_stat = mn_stat + '#' + str(itsf_arr[2])

            print('FI:' + fld_ids)
            print('FN:' + fld_nms)
            print('IL:' + info_lvl)
            print('MS:' + mn_stat)

            uniq_codes = fld_ids + ';' + info_lvl + ';' + mn_stat  #### Field ids, Information Level and Mandatory Status (For mandatory and technology-specific user-selected fields)

            participants_arr = Study.objects.get(study_id=study_id_final)
            participants = participants_arr.participant
            num_part = ''
            if type(participants) is int:
                num_part = int(participants)
            else:
                num_part = str(participants)

            print('NSP: ' + participants)

            ##### Excel Template Preparation Code
            #def export_to_excel(request):
            response = HttpResponse(content_type='application/ms-excel')
            response['Content-Disposition'] = 'attachment; filename="SM_' + project_id + '_' + study_id_final + '_' + sampl_type_id_display + '.xlsx"'
            ex_fn = 'SM_' + project_id + '_' + study_id_final + '_' + sampl_type_id_display + '_0.xlsx'
            ex_fn_incomp = 'SM_' + project_id + '_' + study_id_final + '_' + sampl_type_id_display + '_'

            excel_file_id_arr = excel_file_upload_download.objects.all().values('id').filter(user_id=userid,db_status='D',excel_file_nm__contains=ex_fn_incomp).order_by('-id')
            
            if len(excel_file_id_arr) >= 1:
                excel_file_id_db = excel_file_id_arr.values()[0]['id']
                excel_file_id_db = excel_file_id_db + 1
                ex_fn = 'SM_' + project_id + '_' + study_id_final + '_' + sampl_type_id_display + '_' + str(excel_file_id_db) + '.xlsx'


            print('Excel file name: '+ex_fn)
            wb = Workbook()
            ws = wb.active
            ws.title = "IBIA Sample Data Submission"            
            

            organism_name_arr = []

            ########### Handling input data from fields common to all imaging types  ##########
            if request.POST["sample_type_id"] == '':                
                organism_name_arr = request.POST.getlist('organism_name[]')
                taxon_id_arr = request.POST.getlist('taxon_id[]')
                source_organ_arr = request.POST.getlist('source_organ[]')
                laterality_arr = request.POST.getlist('laterality[]')
                source_tissue_arr = request.POST.getlist('source_tissue[]')
                cell_line_arr = request.POST.getlist('cell_line[]')
                cell_organelle_arr = request.POST.getlist('cell_organelle[]')
                print('\nCommon Information Type Fields Array:\n')
                print(organism_name_arr,taxon_id_arr,source_organ_arr,laterality_arr,source_tissue_arr,cell_line_arr,cell_organelle_arr)
            else:
                organism_name_arr = ['1']

            images_num_arr = request.POST.getlist('images_num[]')

            if images_num_arr[0] == '':
                images_num_arr[0] = images_num_arr[1]

            images_num = int(images_num_arr[0])

            token_id = sample_excel_template_file_record.objects.create(study_id=study_id_final,field_ids=fld_ids,fields_info_lvl=info_lvl,fields_mandate_status=mn_stat,fields_header_nms=fld_nms,Sample_Type_ID_Display=samples_common_fields.objects.get(Sample_Type_ID_Display=sampl_type_id_display),num_excel_rows=images_num,excel_template_file_nm=ex_fn,user_id=userid)


            print(token_id)
            print(token_id.excel_id)
            token_id_final = token_id.excel_id

            ### Print headers in Excel file
            uniq_codes = 'SMTID#' + str(token_id_final) + ';' + uniq_codes### Token for Excel Template added in Excel Template Itself
            fld_nms_hd = fld_nms.split("#")
            uniq_codes_hd = uniq_codes.split(";")
            ws.append(uniq_codes_hd)
            ws.append(fld_nms_hd)     


            sample_dentifier_local = ''
            print('\nNo of Images Array:\n')
            print(images_num_arr)
            #print(len(organism_name))
            for i in range(len(organism_name_arr)):                
                print('\nCommon Information Type '+str(i)+':\n')                
                images_num = int(images_num_arr[i])
                #print(images_num)
                for img_no in range(images_num):
                    #print(img_no)
                    #print(project_id,study_id_final,sampl_type_id_display,organism_name_arr[i],taxon_id_arr[i],source_organ_arr[i],laterality_arr[i],source_tissue_arr[i],cell_line_arr[i],cell_organelle_arr[i],images_num_arr[i],sample_dentifier_local)
                    print(sampl_type_id_display,sample_dentifier_local)
                    #ws.append([project_id,study_id_final,sampl_type_id_display,organism_name_arr[i],taxon_id_arr[i],source_organ_arr[i],laterality_arr[i],source_tissue_arr[i],cell_line_arr[i],cell_organelle_arr[i],images_num_arr[i],sample_dentifier_local])
                    ws.append([sampl_type_id_display,sample_dentifier_local])

            print('\n')
                        
            # Save the workbook to the HttpResponse
            wb.save(response)
            wb.save('media/tmp_sample_templates/' + ex_fn)

            uploaded_file_url = ex_fn

            excel_file_upload_download.objects.create(study_id=study_id_final,sample_type_id=sampl_type_id_display,excel_file_nm=ex_fn,file_status='Generated',file_type='Sample',file_path='tmp_sample_templates',user_id=userid)


            context = {'db_data': stud_arr, 'sample_fields': sample_fields_arr, 'uploaded_file_url': uploaded_file_url, 'sample_type_id_arr': sample_type_id_arr} 
            
            return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)
            
            # messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Sample Data.'+'The Unique Sample Id is : '+"'"+str(form_processed.sample_id)+"'") #showing a success message
            # return redirect('experiment_upload') #url of the Step2 generate CSV template 
    
    ### Code to upload sample excel template file and save data in the database
    elif request.method=='POST' and 'upload_template_data' in request.POST:
        # print(authlist_form.errors)
        s_form = SampleExcelUploadForm(request.POST)         
        print(s_form.errors)
        print(s_form.errors)       

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("Form Valid, OK")            
            form_processed = s_form.save(commit=False)         
            study_id_rw = request.POST["study_id_excel"] 
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            sample_data_file_name = request.FILES["sample_data"]  
            sample_data_file_name2 = sample_data_file_name.name
            print(study_id_rw)
            print(study_id_final)
            print(sample_data_file_name)
            print(sample_data_file_name2)
            form_processed.Study_Reference_ID = study_id_final
            form_processed.sample_excel_file = sample_data_file_name
            excel_file = request.FILES["sample_data"]

            # Get the file extension
            file_extension = excel_file.name.split('.')[-1].lower()

            if file_extension != 'xlsx':
                messages.error(request, 'The uploaded file must have a .xlsx extension.')
                return redirect('sample_upload')

            form_processed.user_id = userid 
            wb = openpyxl.load_workbook(excel_file)
            sh = wb.active
            print(sh.title)
            #print(worksheet)
            #max_col = worksheet.max_column
            
            ##########################################################################
            ##### Validation for Study ID and Excel Template ID ######################
            ##########################################################################

            #### Samples Excel Template Token ID for validation
            static_vals = sh.cell(row=1, column=1).value + ';' + sh.cell(row=1, column=2).value + ';' + sh.cell(row=1, column=3).value + ';' + sh.cell(row=1, column=4).value
            print(static_vals)
            static_vals_arr = static_vals.split(';')            

            SMT_ID_raw = static_vals_arr[0]
            SMT_ID = static_vals_arr[0].split('#')
            SMT_ID_final = SMT_ID[1]
            rows_in_excel = sh.max_row - 2
            user_id = userid
            Field_headers_list = ''
            styp_ids = {}

            msg_txt = ''

            excel_id_arr = sample_excel_template_file_record.objects.all().filter(excel_id=SMT_ID_final,user_id=userid,study_id=study_id_final)## Check Excel Template ID to ensure that template is through IBIA Sample Module
            #print(excel_id_arr.count())

            if excel_id_arr.count() != 1:
                msg_txt = 'According to IBIA records, the uploaded excel template id does not match with the selected Study Accession! Please upload the template carefully.'
                messages.add_message(request, messages.ERROR, 'Study Accession: '+"'"+str(study_id_final)+"'"+' and excel template id mismatch found! Possibly, you are trying to upload a \"wrong Excel Template File\". '+msg_txt) #showing an error message
                return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

            ############################################################
            ##### Validation for Excel sheet name ######################
            ############################################################

            if sh.title != 'IBIA Sample Data Submission':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Sample records for Study Accession: '+"'"+str(study_id_final)+"'"+'. The possible error is that you are trying to upload a \"wrong Excel Sheet\".') #showing an error message
                return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

            ############################################################
            ##### Validation for Data values in Excel sheet rows ########
            ############################################################

            vals_in_rows_chk = 'y'
            vali_rows_data_cnt = 1
            for value in sh.iter_rows(values_only=True):
                if vali_rows_data_cnt > 2 and None in value:
                    print(value)
                    vals_in_rows_chk = 'n'
                vali_rows_data_cnt = vali_rows_data_cnt + 1

            print(vals_in_rows_chk)

            if vals_in_rows_chk == 'n':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Sample records for Study Accession: '+"'"+str(study_id_final)+"'"+'. The possible error is that any of the excel cell(s) is either empty/blank or filled with \"None\" value. Please fill all the Excel cells with either data values or \'N/A\', to successfully upload the sample records. \"None\" should not be filled in empty cells, however, \"N/A\" can be filled.') #showing an error message
                return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

            #filename = form_processed.save('media/tmp_sample_templates_filled/'+excel_file)
            #uploaded_file_url = fs.url(filename)
 
            excel_data = list()

            #print('F_IDs: ' + sh.cell(row=1, column=1).value)## Field IDs
            #print('IL: ' + sh.cell(row=1, column=2).value)## Information Level
            #print('MS: ' + sh.cell(row=1, column=3).value)## Mandatory Status

            # iterate through excel and collect headers and Sample Type ID Display data
            for rk in range(1, sh.max_row+2):
                if rk == 2:
                    row_data = list() 
                    print("\n#####  #####  ###### ######\t" + str(rk))
                    #print("Row ", rk, " data :")
                    if sh.cell(row=rk, column=1).value is not None:
                        for jk in range(1, sh.max_column+1):
                            cell_obj_hdrs = sh.cell(row=rk, column=jk)   
                            Field_headers_list = Field_headers_list +  str(cell_obj_hdrs.value) + '#'                   
                            print([str(jk)], cell_obj_hdrs.value, end="\t")

                        Field_headers_list = re.sub(r"#$", "", Field_headers_list)
                elif rk > 2:### For Sample Type IDs uniqueness testing in Excel template (based on keys number, if more than one key, send error message)
                    if sh.cell(row=rk, column=1).value is not None:
                        #print('\n')
                        #print(rk)
                        styp_ids_tmp = sh.cell(row=rk, column=1)
                        #print(styp_ids_tmp.value)
                        styp_ids[styp_ids_tmp.value] = 'STIDS_CHK'

            fldd_ids_v = static_vals_arr[1]
            fldd_info_lvl_v = static_vals_arr[2]
            fldd_mandt_v = static_vals_arr[3]

            sm_typ_id = sh.cell(row=3, column=1).value
            print(sm_typ_id)

            print(SMT_ID_final)
            print(rows_in_excel)
            print(user_id)
            print(Field_headers_list)
            print(styp_ids)

            if len(styp_ids.keys()) == 1:
                styp_id_list = list(styp_ids.keys())
                styp_id = styp_id_list[0]
                print(styp_id)
                sampl_typ_chk_arr = samples_common_fields.objects.all().values('Sample_Type_ID','Sample_Type_ID_Display').filter(user_id=userid,Study_ID=study_id_final,Sample_Type_ID_Display=styp_id)## Check Excel Template ID to ensure that template is through IBIA Sample Module
                if sampl_typ_chk_arr.count() == 1:
                    #print(sampl_typ_chk_arr[0]['Sample_Type_ID'])
                    #print(sampl_typ_chk_arr[0]['Sample_Type_ID_Display'])
                    styp_id_pk = sampl_typ_chk_arr[0]['Sample_Type_ID']
                else:
                    messages.add_message(request, messages.ERROR, 'A change in Sample Type ID is detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Sample Type ID\" value in the generated excel template.') #showing an error message
                    return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

                sampl_typ_chk_arr_final = sample_excel_template_file_record.objects.all().filter(Sample_Type_ID_Display=styp_id_pk,excel_id=SMT_ID_final,user_id=userid,study_id=study_id_final)## Check excel token id and sample type id combination

                if sampl_typ_chk_arr_final.count() != 1:
                    messages.add_message(request, messages.ERROR, 'A change in Sample Type ID is detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Sample Type ID\" value in the generated excel template.') #showing an error message
                    return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)
            elif len(styp_ids.keys()) >= 2:
                messages.add_message(request, messages.ERROR, 'Some changes in Sample Type ID are detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Sample Type ID\" value in the generated excel template.') #showing an error message
                return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

            print(fldd_ids_v)# Field IDs
            print(fldd_info_lvl_v)# Info Level
            print(fldd_mandt_v)# Mandatory Status

            sampl_type_id_arr = samples_common_fields.objects.all().values('Project_ID','Study_ID','Sample_Type_ID').filter(Sample_Type_ID_Display=sm_typ_id)
            print(sampl_type_id_arr)

            prj_id = sampl_type_id_arr[0]['Project_ID']
            stdy_id = sampl_type_id_arr[0]['Study_ID']
            sm_typ_id_pk = sampl_type_id_arr[0]['Sample_Type_ID']

            stdy_id_arr1 = stdy_id.split("S_")###### Prepared Sample ID to Display
            print(stdy_id_arr1[0])
            sampl_abbrev = stdy_id_arr1[0]
            print(sampl_abbrev)

            ########## Excel Template Structure Validation Step by step....


            if msg_txt != '':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Samples for Study Accession: '+"'"+str(study_id_final)+"'"+'. The errors are: '+msg_txt) #showing a success message
                return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

            rows_arr = sample_excel_template_file_record.objects.all().values('excel_id','field_ids','fields_info_lvl','fields_mandate_status','fields_header_nms','Sample_Type_ID_Display_id','num_excel_rows').filter(excel_id=SMT_ID_final,user_id=userid)## Check Excel Template ID to ensure that template is through IBIA Sample Module
            #print(rows_arr[0]['num_excel_rows'])
            excel_id_in_db = excel_id_only_in_db = str(rows_arr[0]['excel_id'])
            excel_id_in_db = 'SMTID#' + excel_id_in_db
            rows_in_db = int(rows_arr[0]['num_excel_rows'])
            field_ids_in_db = str(rows_arr[0]['field_ids'])
            fields_info_lvl_in_db = str(rows_arr[0]['fields_info_lvl'])
            fields_mandate_status_in_db = str(rows_arr[0]['fields_mandate_status'])
            fields_header_nms_in_db = str(rows_arr[0]['fields_header_nms'])
            Sample_Type_ID_Display_id_in_db = str(rows_arr[0]['Sample_Type_ID_Display_id'])

            if rows_in_excel > rows_in_db:
                msg_txt = msg_txt + 'The number of images in uploaded excel are more than that specified during template generation on IBIA.'

            if rows_in_excel < rows_in_db:
                msg_txt = msg_txt + 'The number of images in uploaded excel are lesser than that specified during template generation on IBIA.'

            #print(rows_arr[0]['num_excel_rows'])
            rows_in_db = int(rows_arr[0]['num_excel_rows'])

            if rows_in_excel > rows_in_db:
                msg_txt = msg_txt + 'The number of images in uploaded excel are more than that specified during template generation on IBIA. Please correct the number of images/rows in excel to be uploaded.'
            if SMT_ID_raw != excel_id_in_db:
                msg_txt = msg_txt + 'The first row\'s first column of the uploaded excel template do not match with the IBIA generated excel template.'
            if fldd_ids_v != field_ids_in_db:
                msg_txt = msg_txt + 'The first row\'s second column of the uploaded excel template do not match with the IBIA generated excel template.'
            if fldd_info_lvl_v != fields_info_lvl_in_db:
                msg_txt = msg_txt + 'The first row\'s third column of the uploaded excel template do not match with the IBIA generated excel template.'
            if fldd_mandt_v != fields_mandate_status_in_db:
                msg_txt = msg_txt + 'The first row\'s fourth column of the uploaded excel do not match with the IBIA generated excel template.'
            if Field_headers_list != fields_header_nms_in_db:
                msg_txt = msg_txt + 'The second row of uploaded excel template (field headers/names) do not match with the IBIA generated excel template.'

            #############################################################################################
            ########## Sample IDs, Sample Identifiers pair Validation using samples_distinct_fields table
            #############################################################################################

            samples_identifier_arr = samples_distinct_fields.objects.filter(user_id=userid,Study_ID=study_id_final,db_status='D').values('Sample_ID_Display','Sample_Identifier','sample_update_status').exclude(exp_update_status='V')

            sid_idf_arr = list()
            sid_idf_status_arr = {}
            if len(samples_identifier_arr) >= 1:
                for sid_idf in samples_identifier_arr:
                    sm_id = sid_idf['Sample_ID_Display']
                    si = sid_idf['Sample_Identifier']
                    status = sid_idf['sample_update_status']
                    k = si
                    v = sm_id+';'+si+';'+status
                    sid_idf_status_arr[k] = v
                    sid_idf_arr.append(si)

            #print(sid_idf_arr)

            print("\n\nError messages are: ")
            print(msg_txt)

            if msg_txt != '':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Samples for Study Accession: '+"'"+str(study_id_final)+"'"+'. The suggested errors may be: '+msg_txt+' Please resolve the issue(s) before uploading once again.') 
                return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)

            fldd_ids = static_vals_arr[1].split('#')
            fldd_info_lvl = static_vals_arr[2].split('#')
            fldd_mandt = static_vals_arr[3].split('#')

            s = '#'

            Field_ids_list = s.join(fldd_ids[2:])
            Field_info_level = s.join(fldd_info_lvl[2:])
            Field_mandat_status = s.join(fldd_mandt[2:])

            vls = ''

            next_page_message = ''

            # iterate through excel and display data
            for i in range(1, sh.max_row+2):
                if i >= 3:
                    row_data = list() 
                    print("\n#####  #####  ###### ######\t" + str(i))
                    #print("Row ", i, " data :")
                    if sh.cell(row=i, column=1).value is not None:
                        Field_values_list = ''
                        for j in range(3, sh.max_column+1):
                            cell_obj = sh.cell(row=i, column=j)   
                            Field_values_list = Field_values_list +  str(cell_obj.value) + '#'                   
                            print([str(j)], cell_obj.value, end="\t")

                        Field_values_list = re.sub(r"#$", "", Field_values_list)
                        print(Field_values_list)
                        sampl_id_display = ''

                        try:
                            last_sample_id_tabl = samples_distinct_fields.objects.all().values('Sample_ID').order_by('-Sample_ID')[:1]
                            print(last_sample_id_tabl.values()[0]['Sample_ID'])
                            last_auto_gen_smpl_id = last_sample_id_tabl.values()[0]['Sample_ID']
                            sampl_id_display_pre = last_auto_gen_smpl_id + 10000000000 + 1
                            sampl_id_display = sampl_abbrev + 'SM_' + str(sampl_id_display_pre)
                            print(sampl_id_display)
                        except:
                            sampl_id_display_pre = 10000000000 + 1
                            sampl_id_display = sampl_abbrev + 'SM_' + str(sampl_id_display_pre)
                            print(sampl_id_display)

                        sampl_type_id = sh.cell(row=i, column=1).value                        
                        sampl_id = sh.cell(row=i, column=2).value                        
                        print(sampl_id)

                        #Field_ids_list = static_vals_arr[0]
                        #Field_values_list = '1#tst#2'
                        #Field_info_level = static_vals_arr[1]
                        #Field_mandat_status = static_vals_arr[2]
                        user_id = userid
                        
                        ###### Insertion of data in "samples_distinct_fields" table of PostgreSQL

                        sid_idf = sampl_id
                        if sid_idf in sid_idf_arr:
                            print(sid_idf)
                            sid_idf_all = sid_idf_status_arr[sid_idf].split(";")
                            sampl_id_display = sid_idf_all[0]
                            sidf_only = sid_idf_all[1]
                            print(sid_idf_all[2])

                            if sid_idf_all[2] == 'I':### Update Samples entry database submission
                                vls_1 = samples_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_Identifier=sampl_id, Sample_ID_Display=sampl_id_display, sample_template_excel_id=sample_excel_template_file_record.objects.get(excel_id=SMT_ID_final), db_status='D').update(Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, sample_update_status='U', Sample_Type_ID=samples_common_fields.objects.get(Sample_Type_ID=sm_typ_id_pk), user_id=userid)
                                print(prj_id, stdy_id, sampl_id, sampl_id_display, SMT_ID_final, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, 'U', sm_typ_id_pk, userid)
                                print('First Update..')
                                #messages.add_message(request, messages.SUCCESS, 'Successfully Updated the Sample Data.'+' Please refer to Samples for Study Accession: '+"'"+str(study_id_final)+"'") #showing a success message
                                next_page_message = 'Successfully Updated the Sample Data.'+' Please refer to Samples for Study Accession: '+"'"+str(study_id_final)+"'" #showing a success message
                            elif sid_idf_all[2] == 'U':### Update Samples entry database submission
                                vls_1 = samples_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_Identifier=sampl_id, Sample_ID_Display=sampl_id_display, sample_template_excel_id=sample_excel_template_file_record.objects.get(excel_id=SMT_ID_final), db_status='D').update(Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, sample_update_status='U', Sample_Type_ID=samples_common_fields.objects.get(Sample_Type_ID=sm_typ_id_pk), user_id=userid)
                                print(prj_id, stdy_id, sampl_id, sampl_id_display, SMT_ID_final, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, 'U', sm_typ_id_pk, userid)
                                print('Second and Other Updates..')
                                #messages.add_message(request, messages.SUCCESS, 'Successfully Updated the Sample Data.'+' Please refer to Samples for Study Accession: '+"'"+str(study_id_final)+"'") #showing a success message
                                next_page_message = 'Successfully Updated the Sample Data.'+' Please refer to Samples for Study Accession: '+"'"+str(study_id_final)+"'" #showing a success message

                        else:### New Samples entry database submission
                                vls_1 = samples_distinct_fields.objects.create(Project_ID=prj_id, Study_ID=stdy_id, Sample_Identifier=sampl_id, Sample_ID_Display=sampl_id_display, sample_template_excel_id=sample_excel_template_file_record.objects.get(excel_id=SMT_ID_final), Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, Sample_Type_ID=samples_common_fields.objects.get(Sample_Type_ID=sm_typ_id_pk), user_id=userid)
                                print(prj_id, stdy_id, sampl_id, sampl_id_display, SMT_ID_final, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, sm_typ_id_pk, userid)

                                print('New Insert')
                                #messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Sample Data.'+' Please refer to Samples for Study Accession: '+"'"+str(study_id_final)+"'") #showing a success message
                                next_page_message = 'Successfully Uploaded the Sample Data.'+' Please refer to Samples for Study Accession: '+"'"+str(study_id_final)+"'" #showing a success message

            ########################################
            ### Save Filled Excel Template on Server
            ########################################
            
            ex_fn = 'Filled_'+sample_data_file_name2

            excel_file_id_arr = excel_file_upload_download.objects.all().values('id').filter(user_id=userid,db_status='D',excel_file_nm=ex_fn).order_by('-id')

            if len(excel_file_id_arr) >= 1:
                excel_file_id_db = excel_file_id_arr.values()[0]['id']
                excel_file_id_db = excel_file_id_db + 1
                ex_fn = str(excel_file_id_db) + '_' + sample_data_file_name2

            with open('media/tmp_sample_templates_filled/'+ex_fn, 'wb+') as destination:
                for chunk in excel_file.chunks():
                    destination.write(chunk)

            excel_file_upload_download.objects.create(study_id=study_id_final, excel_file_nm=ex_fn, file_status='Uploaded', file_type='Sample', file_path='tmp_sample_templates_filled', user_id=userid, sample_type_id=sampl_type_id)
            messages.add_message(request, messages.SUCCESS, next_page_message)

            return redirect('sample_display')

    else:
        s_form=SampleForm()        
        #return render(request, 'file_upload1/meta_upload2.html', context)
        return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)
        

@login_required
@csrf_exempt
def meta_form3(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    ftpusername=request.user.profile.ftp_username
    ftppassword=request.user.profile.ftp_password
    projectaccession=''
    studyaccession=''
    s_form = SampleForm()
    exp_arr  = experiments_common_fields.objects.all().filter(user_id=userid)
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title').filter(user_id=userid, submitter_status='NS')
    exp_fields_arr  = experiments_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').filter(db_status='D').order_by('Field_Name').distinct()
    print(exp_fields_arr)
    context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr, 'exp_arr': exp_arr}        

    ### Code to generate sample excel template file (based on users choice selection)

    if request.method=='POST' and 'generate_template' in request.POST:
        s_form = SampleForm(request.POST)
        print(s_form.errors)
        form_processed = s_form.save(commit=False)

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("Form Valid, OK")
            study_id_rw = request.POST["study_id"]
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            print(study_id_final)
            proj_rw = study_id_arr[0]
            proj_arr = Project.objects.get(id=proj_rw)
            img_id_final = study_id_arr[2]
            #print(img_id_final)
            #print(proj_arr.project_id)
            project_id = proj_arr.project_id
            print('Project ID: ' + project_id)
            sample_ids = request.POST.getlist('sample_ids[]')
            samp_ids_arr_4_validation = sample_ids[0].splitlines()
            print(samp_ids_arr_4_validation)

            common_fields_arr = experiments_master.objects.filter(Imaging_Type_ID='54').values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_ID').filter(db_status='D')
            imaging_type_sp_fields = request.POST.getlist('imaging_type_sp_fields','')

            #################################################################################################################################
            ############# Validation 1: Check Experiment registration status for user submitted Sample IDs and their erroneous status too
            #################################################################################################################################

            sample_identifier_arr = samples_distinct_fields.objects.filter(user_id=userid,Study_ID=study_id_final,exp_update_status='NI',db_status='D',Sample_ID_Display__in=samp_ids_arr_4_validation).values('Sample_ID_Display','Sample_Identifier')

            print(sample_identifier_arr)
            print(len(sample_identifier_arr))

            if len(sample_identifier_arr) < 1:############# Redirect on Experiment page if no any useful user submitted Sample ID is found else go for excel template generation 
                messages.add_message(request, messages.ERROR, 'Excel template generation failed for Study Accession: ' + study_id_final + ' because the submitted Sample IDs are either already registered in any Experiment or flagged as erroneous by you!') #showing an error message
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            '''
            ## Sample Identifier Assignment to Sample ID
            sample_identifier_arr_final =  dict()
            for sample_flds in sample_identifier_arr:
                #print(sample_flds['Sample_ID_Display'],sample_flds['Sample_Identifier'])
                sample_id = sample_flds['Sample_ID_Display']
                sample_dentifier = sample_flds['Sample_Identifier']
                sample_identifier_arr_final[sample_id] = sample_dentifier
            '''

            img_sp_fields_arr = experiments_master.objects.filter(Imaging_Type_ID=img_id_final).values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').filter(db_status='D')

            #print(study_id_arr)
            print('Study ID: ' + study_id_final)
            #print(common_fields_arr)

            fld_ids = "ET#SM#SI#IFN#MD"
            fld_nms = 'Experiment Type ID#Sample ID#Sample Identifier#Image File Name with Path*#MD5 Checksum*'
            info_lvl = "1#1#1#1#1"
            mn_stat = "1#1#1#1#1"
            for c in common_fields_arr:
                #print(str(c['Field_ID']) + c['Field_Name'])
                fld_ids = str(fld_ids) + '#' + str(c['Field_ID'])
                fld_nms = fld_nms + '#' + str(c['Field_Name']) + '*'
                info_lvl = info_lvl + '#' + str(c['Information_Level'])
                mn_stat = mn_stat + '#' + str(c['Mandatory_Status'])

            fld_id_nm_arr = {}
            for c1 in img_sp_fields_arr:
                #print(str(c1['Field_ID']) + c1['Field_Name'])
                if c1['Mandatory_Status'] == 2:## For non-mandatory
                    fid = c1['Field_ID']
                    fnm = c1['Field_Name']
                    fld_id_nm_arr[fid] = fnm
                elif c1['Mandatory_Status'] == 1:## For mandatory fields
                    fld_ids = str(fld_ids) + '#' + str(c1['Field_ID'])
                    fld_nms = fld_nms + '#' + str(c1['Field_Name']) + '*'
                    info_lvl = info_lvl + '#' + str(c1['Information_Level'])
                    mn_stat = mn_stat + '#' + str(c1['Mandatory_Status'])

            imaging_type_sp_fields = list(filter(str.strip, imaging_type_sp_fields))
            print(imaging_type_sp_fields)
            print(len(imaging_type_sp_fields))
            print(fld_id_nm_arr)

            if len(imaging_type_sp_fields) >= 1:
                for itsf in imaging_type_sp_fields:
                    print(itsf)
                    itsf_arr = itsf.split('#')
                    filid = int(itsf_arr[0])
                    fld_n = fld_id_nm_arr[filid]
                    fld_nms = fld_nms + '#' + fld_n
                    fld_ids = fld_ids + '#' + str(itsf_arr[0])
                    info_lvl = info_lvl + '#' + str(itsf_arr[1])
                    mn_stat = mn_stat + '#' + str(itsf_arr[2])

            print('FI:' + fld_ids)
            print('FN:' + fld_nms)
            print('IL:' + info_lvl)
            print('MS:' + mn_stat)

            participants_arr = Study.objects.get(study_id=study_id_final)
            participants = participants_arr.participant
            num_part = ''
            if type(participants) is int:
                num_part = int(participants)
            else:
                num_part = str(participants)
            print('NSP: ' + participants)

            ##### Excel Template Preparation Code
            #def export_to_excel(request):
            wb = Workbook()
            ws = wb.active
            ws.title = "IBIA Experiment Data Submission"

            # Add data from the model
            #products = Product.objects.all()
            #for product in products:
            #    ws.append([product.name, product.price, product.quantity])
            

           ########################################### Experiment Type Registration to generate unique Experiment Type ID ###########
            exp_type_id_display = ''
            img_type_arr = request.POST.getlist('img_type[]')

            ####  Generate new Experiment Type ID ###########
            if request.POST["exp_typ_id"] == '':
                stdy_id_arr11 = study_id_final.split("S_")###### Prepared Experiment ID to Display
                print(stdy_id_arr11[0])
                exp_typ_abbrev = stdy_id_arr11[0]

                try:
                    last_exp_type_id_tabl = experiments_common_fields.objects.all().values('Experiment_Type_ID').order_by('-Experiment_Type_ID')[:1]
                    print(last_exp_type_id_tabl.values()[0]['Experiment_Type_ID'])
                    last_auto_gen_exp_type_id = last_exp_type_id_tabl.values()[0]['Experiment_Type_ID']
                    exp_type_id_display_pre = last_auto_gen_exp_type_id + 10000000000 + 1
                    exp_type_id_display = exp_typ_abbrev + 'ET_' + str(exp_type_id_display_pre)
                    print(exp_type_id_display)
                except:
                    exp_type_id_display_pre = 10000000000 + 1
                    exp_type_id_display = exp_typ_abbrev + 'ET_' + str(exp_type_id_display_pre)
                    print(exp_type_id_display)

                ########### Handling input data from fields common to all imaging types  ##########

                #sample_ids = request.POST.getlist('sample_ids[]')## April 18, 2024 commented
                exp_design_arr = request.POST.getlist('exp_design[]')
                exp_design = str(exp_design_arr[0]).strip()
                img_anno_arr = request.POST.getlist('img_anno[]')
                img_anno = str(img_anno_arr[0]).strip()
                instrument_name_arr = request.POST.getlist('instrument_name[]')
                instrument_name = str(instrument_name_arr[0]).strip()
                instrument_type_arr = request.POST.getlist('instrument_type[]')
                instrument_type = str(instrument_type_arr[0]).strip()
                instrument_manufacturer_arr = request.POST.getlist('instrument_manufacturer[]')
                instrument_manufacturer = str(instrument_manufacturer_arr[0]).strip()
                instrument_model_arr = request.POST.getlist('instrument_model[]')
                instrument_model = str(instrument_model_arr[0]).strip()
                img_type_arr = request.POST.getlist('img_type[]')
                #print('chk_img'+img_type_arr)
                img_type = str(img_type_arr[0]).strip()
                print(img_type)
                sample_dentifier_local = ''
                print('\nCommon Information Type Fields Array:\n')
                #print(sample_ids,exp_design_arr,img_anno_arr,instrument_name_arr,instrument_type_arr,instrument_manufacturer_arr,instrument_model_arr,img_type_arr)
                #print(sample_identifier_arr_final.keys(),exp_design_arr,img_anno_arr,instrument_name_arr,instrument_type_arr,instrument_manufacturer_arr,instrument_model_arr,img_type_arr)
                #print(len(organism_name))


                ###### Insertion of common fields data in "experiments_common_fields" table of PostgreSQL to generate unique Sample Type ID ###########

                exp_type_id_display_arr = experiments_common_fields.objects.all().values('Experiment_Type_ID_Display').filter(Project_ID=project_id, Study_ID=study_id_final, experimental_design=exp_design, images_annotations_desc=img_anno, instrument_name=instrument_name, instrument_type=instrument_type, instrument_manufacturer=instrument_manufacturer, instrument_model=instrument_model, user_id=userid)

                if len(exp_type_id_display_arr) == 1:
                    exp_type_id_display = exp_type_id_display_arr.values()[0]['Experiment_Type_ID_Display']
                else:
                    experiments_common_fields.objects.create(Project_ID=project_id, Study_ID=study_id_final, Experiment_Type_ID_Display=exp_type_id_display, experimental_design=exp_design, images_annotations_desc=img_anno, instrument_name=instrument_name, instrument_type=instrument_type, instrument_manufacturer=instrument_manufacturer, instrument_model=instrument_model, user_id=userid)
                    print('commented today May 2, 2024...')
            else:####  Use Already Generated Unique Experiment Type Display ID ###########
                exp_design_arr = ['1']
                exp_type_id_display_raw = request.POST["exp_typ_id"]
                exp_type_id_display_raw_arr = exp_type_id_display_raw.split("#")
                exp_type_id_display_pk_vl = exp_type_id_display_raw_arr[2]
                exp_type_id_display_arr = experiments_common_fields.objects.all().values('Experiment_Type_ID_Display').filter(Experiment_Type_ID=exp_type_id_display_pk_vl, user_id=userid)
                exp_type_id_display = exp_type_id_display_arr.values()[0]['Experiment_Type_ID_Display']

                img_type_arr = request.POST.getlist('img_type[]')
                img_type = str(img_type_arr[0]).strip()
                print(img_type)

            print(exp_type_id_display)

            print('FI:' + fld_ids)
            print('FN:' + fld_nms)
            print('IL:' + info_lvl)
            print('MS:' + mn_stat)

            #################################################################################################################
            ##### Excel template structure data insertion for template structure validation (during data upload by submitter)
            #################################################################################################################

            response = HttpResponse(content_type='application/ms-excel')
            response['Content-Disposition'] = 'attachment; filename="E_' + project_id + '_' + study_id_final + '_' + exp_type_id_display + '.xlsx"'
            ex_fn = 'E_' + project_id + '_' + study_id_final + '_' + exp_type_id_display + '_0.xlsx'
            ex_fn_incomp = 'E_' + project_id + '_' + study_id_final + '_' + exp_type_id_display + '_'

            excel_file_id_arr = excel_file_upload_download.objects.all().values('id').filter(user_id=userid,db_status='D',excel_file_nm__contains=ex_fn_incomp).order_by('-id')
            print(excel_file_id_arr)
            
            if len(excel_file_id_arr) >= 1:
                excel_file_id_db = excel_file_id_arr.values()[0]['id']
                excel_file_id_db = excel_file_id_db + 1
                ex_fn = 'E_' + project_id + '_' + study_id_final + '_' + exp_type_id_display + '_' + str(excel_file_id_db) + '.xlsx'

            print('Excel file name: '+ex_fn)

            exp_token_id = exp_excel_template_file_record.objects.create(exp_fields_ids=fld_ids,exp_fields_info_lvl=info_lvl,exp_fields_mandate_status=mn_stat,exp_fields_header_nms=fld_nms,Experiment_Type_ID_Display=experiments_common_fields.objects.get(Experiment_Type_ID_Display=exp_type_id_display),img_type=img_type,excel_template_file_nm=ex_fn,study_id=study_id_final,upload_status='Generated',user_id=userid)

            exp_token_id_final = 'ETID#' + str(exp_token_id.exp_excel_id)
            
            print(exp_token_id_final)

            ### Print headers in Excel file
            uniq_codes = exp_token_id_final + ';' + fld_ids + ';' + info_lvl + ';' + mn_stat  #### Field ids, Information Level and Mandatory Status (For mandatory and technology-specific user-selected fields)
            fld_nms_hd = fld_nms.split("#")
            uniq_codes_hd = uniq_codes.split(";")
            ws.append(uniq_codes_hd)
            ws.append(fld_nms_hd)


            for i in range(len(exp_design_arr)):
                print('\nCommon Information Type '+str(i)+':\n')
                #samp_ids = sample_ids[i].splitlines()
                #samp_ids = sample_identifier_arr_final.keys()
                for samp_id in sample_identifier_arr:
                    #print(img_no)
                    print(exp_type_id_display,samp_id['Sample_ID_Display'],samp_id['Sample_Identifier'],'','',img_type_arr[i])
                    ws.append([exp_type_id_display,samp_id['Sample_ID_Display'],samp_id['Sample_Identifier'],'','',img_type_arr[i]])

            print('\n')

            # Save the workbook to the HttpResponse
            wb.save(response)
            wb.save('media/tmp_exp_templates/' + ex_fn)

            uploaded_file_url = ex_fn

            excel_file_upload_download.objects.create(study_id=study_id_final, excel_file_nm=ex_fn, file_status='Generated', file_type='Experiment', file_path='tmp_exp_templates', user_id=userid, sample_type_id=exp_type_id_display)

            context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr, 'uploaded_file_url': uploaded_file_url, 'exp_arr': exp_arr}

            # fs = FileSystemStorage()
            # filename = form_processed.save(ex_fn)
            # uploaded_file_url = fs.url(filename)

            return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            # print(f"Generated study_id: {form_processed.study_id}")
            # print("Form saved successfully.")

            # messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Sample Data.'+'The Unique Sample Id is : '+"'"+str(form_processed.sample_id)+"'") #showing a success message
            # return redirect('experiment_upload') #url of the Step2 generate CSV template

    ### Code to upload sample excel template file and save data in the database
    elif request.method=='POST' and 'upload_template_data' in request.POST:
        s_form = SampleExcelUploadForm(request.POST)
        print(s_form.errors)
        form_processed = s_form.save(commit=False)

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("Form Valid, OK")
            study_id_rw = request.POST["study_id_excel"]
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            sample_data_file_name = request.FILES["exp_data"]
            print(study_id_rw)
            print(study_id_final)
            print(sample_data_file_name)
            form_processed.Study_Reference_ID = study_id_final
            form_processed.sample_excel_file = sample_data_file_name
            excel_file = request.FILES["exp_data"]

            file_extension = excel_file.name.split('.')[-1].lower()

            if file_extension != 'xlsx':
                messages.error(request, 'The uploaded file must have a .xlsx extension.')
                return redirect('experiment_upload')

            exp_data_file_name = excel_file.name
            form_processed.user_id = userid
            wb = openpyxl.load_workbook(excel_file)
            sh = wb.active
            #print(worksheet)
            #max_col = worksheet.max_column

            ########################################
            ### Save Filled Excel Template on Server
            ########################################

            ex_fn = 'Filled_' + exp_data_file_name

            excel_data = list()

            #print('F_IDs: ' + sh.cell(row=1, column=1).value)## Field IDs
            #print('IL: ' + sh.cell(row=1, column=2).value)## Information Level
            #print('MS: ' + sh.cell(row=1, column=3).value)## Mandatory Status

            static_vals = sh.cell(row=1, column=1).value + ';' + sh.cell(row=1, column=2).value + ';' + sh.cell(row=1, column=3).value + ';' + sh.cell(row=1, column=4).value

            print(static_vals)

            #################################################
            ### Validation of Study ID and Excel Template ID
            #################################################

            static_vals_arr = static_vals.split(';')

            ET_ID_raw = static_vals_arr[0]
            ET_ID = static_vals_arr[0].split('#')
            ET_ID_final = ET_ID[1]
            rows_in_excel = sh.max_row - 2
            user_id = userid
            Field_headers_list = ''
            exp_typ_ids = {}
            img_typ = {}

            msg_txt = ''

            exp_excel_template_file_record_arr = exp_excel_template_file_record.objects.all().filter(exp_excel_id=ET_ID_final,user_id=userid,study_id=study_id_final)## Check Excel Template ID to ensure that template is through IBIA Sample Module
            #print(excel_id_arr.count())

            if exp_excel_template_file_record_arr.count() != 1:
                msg_txt = 'According to IBIA records, the uploaded excel template id does not match with the selected Study Accession! Please upload the template carefully.'
                messages.add_message(request, messages.ERROR, 'Study Accession: '+"'"+str(study_id_final)+"'"+' and excel template id mismatch found! Possibly, you are trying to upload a \"wrong Excel Template File\". '+msg_txt) #showing an error message
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            ############################################################
            ##### Validation for Excel sheet name ######################
            ############################################################

            if sh.title != 'IBIA Experiment Data Submission':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Sample records for Study Accession: '+"'"+str(study_id_final)+"'"+'. The possible error is that either you are trying to upload a \"wrong Excel Sheet\" or you have \"renamed the Excel sheet name\" in the Template.') #showing an error message
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            ############################################################
            ##### Validation for Data values in Excel sheet rows ########
            ############################################################

            vals_in_rows_chk = 'y'
            vali_rows_data_cnt = 1
            for value in sh.iter_rows(values_only=True):
                if vali_rows_data_cnt > 2 and None in value:
                    print(value)
                    vals_in_rows_chk = 'n'
                vali_rows_data_cnt = vali_rows_data_cnt + 1

            print(vals_in_rows_chk)

            if vals_in_rows_chk == 'n':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Sample records for Study Accession: '+"'"+str(study_id_final)+"'"+'. The possible error is that any of the excel cell(s) is either empty/blank or filled with \"None\" value. Please fill all the Excel cells with either data values or \'N/A\', to successfully upload the Experiment records. \"None\" should not be filled in empty cells, however, \"N/A\" can be filled.') #showing an error message
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            static_vals_arr = static_vals.split(';')

            fldd_ids = static_vals_arr[1].split('#')
            fldd_info_lvl = static_vals_arr[2].split('#')
            fldd_mandt = static_vals_arr[3].split('#')

            # iterate through excel and collect headers and Sample Type ID Display data
            for rk in range(1, sh.max_row+2):
                if rk == 2:
                    row_data = list()
                    print("\n#####  #####  ###### ######\t" + str(rk))
                    #print("Row ", rk, " data :")
                    if sh.cell(row=rk, column=1).value is not None:
                        for jk in range(1, sh.max_column+1):
                            cell_obj_hdrs = sh.cell(row=rk, column=jk)
                            Field_headers_list = Field_headers_list +  str(cell_obj_hdrs.value) + '#'
                            print([str(jk)], cell_obj_hdrs.value, end="\t")

                        Field_headers_list = re.sub(r"#$", "", Field_headers_list)
                elif rk > 2:### For Sample Type IDs uniqueness testing in Excel template (based on keys number, if more than one key, send error message)
                    if sh.cell(row=rk, column=1).value is not None:
                        #print('\n')
                        #print(rk)
                        exp_typ_ids_tmp = sh.cell(row=rk, column=1)
                        #print(exp_typ_ids_tmp.value)
                        exp_typ_ids[exp_typ_ids_tmp.value] = 'ETIDS_CHK'

                        img_typ_tmp = sh.cell(row=rk, column=6)
                        #print(img_typ_tmp.value)
                        img_typ[img_typ_tmp.value] = 'IMG_TYPE_CHK'

            fldd_ids_v = static_vals_arr[1]
            fldd_info_lvl_v = static_vals_arr[2]
            fldd_mandt_v = static_vals_arr[3]

            ################################################################
            ### Experiment Type ID validation ##############################
            ################################################################

            if len(exp_typ_ids.keys()) == 1:
                exp_typ_id_list = list(exp_typ_ids.keys())
                exp_typ_id = exp_typ_id_list[0]
                print(exp_typ_id)
                exp_typ_chk_arr = experiments_common_fields.objects.all().values('Experiment_Type_ID','Experiment_Type_ID_Display').filter(user_id=userid,Study_ID=study_id_final,Experiment_Type_ID_Display=exp_typ_id)## Check Excel Template ID to ensure that template is through IBIA Sample Module
                if exp_typ_chk_arr.count() == 1:
                    #print(sampl_typ_chk_arr[0]['Sample_Type_ID'])
                    #print(sampl_typ_chk_arr[0]['Sample_Type_ID_Display'])
                    exp_typ_id_pk = exp_typ_chk_arr[0]['Experiment_Type_ID']
                else:
                    messages.add_message(request, messages.ERROR, 'A change in Experiment Type ID is detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Experiment Type ID\" value in the generated excel template.') #showing an error message
                    return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

                exp_typ_chk_arr_final = exp_excel_template_file_record.objects.all().filter(Experiment_Type_ID_Display=exp_typ_id_pk,exp_excel_id=ET_ID_final,user_id=userid,study_id=study_id_final)## Check excel token id and experiment type id combination

                if exp_typ_chk_arr_final.count() != 1:
                    messages.add_message(request, messages.ERROR, 'A change in Experiment Type ID is detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Experiment Type ID\" value in the generated excel template.') #showing an error message
                    return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)
            elif len(exp_typ_ids.keys()) >= 2:
                messages.add_message(request, messages.ERROR, 'Some changes in Experiment Type ID are detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Experiment Type ID\" value in the generated excel template.') #showing an error message
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            ################################################################
            ### Image Type validation ##############################
            ################################################################

            if len(img_typ.keys()) == 1:
                img_typ_list = list(img_typ.keys())
                exp_img_typ = img_typ_list[0]
                print(exp_img_typ)
                exp_img_typ_chk_arr = exp_excel_template_file_record.objects.all().values('img_type').filter(user_id=userid,study_id=study_id_final,exp_excel_id=ET_ID_final,img_type=exp_img_typ)## Check Excel Template ID to ensure that template is through IBIA Sample Module
                if exp_img_typ_chk_arr.count() == 1:
                    exp_img_typ_chking = exp_img_typ_chk_arr[0]['img_type']
                else:
                    messages.add_message(request, messages.ERROR, 'A change in \"Image Type\" column\'s value is detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Image type (Original / Derived / Unknown)*\" column\'s value in the generated excel template.') #showing an error message
                    return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)
            elif len(img_typ.keys()) >= 2:
                messages.add_message(request, messages.ERROR, 'Some changes in \"Image type (Original / Derived / Unknown)*\" column\'s value are detected for Study Accession: '+"'"+str(study_id_final)+"'"+'. Please don\'t change the \"Image type (Original / Derived / Unknown)*\" column\'s value in the generated excel template.') #showing an error message
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            ################################################################
            ########## Excel Template Structure Validation Step by step....
            ################################################################

            rows_arr = exp_excel_template_file_record.objects.all().values('exp_excel_id','exp_fields_ids','exp_fields_info_lvl','exp_fields_mandate_status','exp_fields_header_nms','img_type','Experiment_Type_ID_Display_id').filter(exp_excel_id=ET_ID_final,user_id=userid)## Check Excel Template ID to ensure that template is through IBIA Sample Module
            #print(rows_arr[0]['num_excel_rows'])
            excel_id_in_db = str(rows_arr[0]['exp_excel_id'])
            excel_id_in_db = 'ETID#' + excel_id_in_db
            field_ids_in_db = str(rows_arr[0]['exp_fields_ids'])
            fields_info_lvl_in_db = str(rows_arr[0]['exp_fields_info_lvl'])
            fields_mandate_status_in_db = str(rows_arr[0]['exp_fields_mandate_status'])
            fields_header_nms_in_db = str(rows_arr[0]['exp_fields_header_nms'])
            exp_Type_ID_Display_id_in_db = str(rows_arr[0]['Experiment_Type_ID_Display_id'])

            if ET_ID_raw != excel_id_in_db:
                msg_txt = msg_txt + 'The first row\'s first column of the uploaded excel template do not match with the IBIA generated excel template.'
            if fldd_ids_v != field_ids_in_db:
                msg_txt = msg_txt + 'The first row\'s second column of the uploaded excel template do not match with the IBIA generated excel template.'
            if fldd_info_lvl_v != fields_info_lvl_in_db:
                msg_txt = msg_txt + 'The first row\'s third column of the uploaded excel template do not match with the IBIA generated excel template.'
            if fldd_mandt_v != fields_mandate_status_in_db:
                msg_txt = msg_txt + 'The first row\'s fourth column of the uploaded excel do not match with the IBIA generated excel template.'
            if Field_headers_list != fields_header_nms_in_db:
                msg_txt = msg_txt + 'The second row of uploaded excel template (field headers/names) do not match with the IBIA generated excel template.'

            #############################################################################################
            ########## Sample IDs, Sample Identifiers pair Validation using samples_distinct_fields table
            #############################################################################################

            samples_identifier_arr = samples_distinct_fields.objects.filter(user_id=userid,Study_ID=study_id_final,db_status='D').values('Sample_ID_Display','Sample_Identifier','exp_update_status').exclude(exp_update_status='V')

            sid_idf_arr = list()
            sid_idf_status_arr = {}
            for sid_idf in samples_identifier_arr:
                sm_id = sid_idf['Sample_ID_Display']
                si = sid_idf['Sample_Identifier']
                status = sid_idf['exp_update_status']
                k = sm_id+';'+si
                v = sm_id+';'+si+';'+status
                sid_idf_status_arr[k] = v
                sid_idf_arr.append(si)

            #print(sid_idf_arr)

            print("\n\nError messages are: ")
            print(msg_txt)

            if msg_txt != '':
                messages.add_message(request, messages.ERROR, 'Some error(s) has occurred during the upload of Samples for Study Accession: '+"'"+str(study_id_final)+"'"+'. The suggested errors may be: '+msg_txt+' Please resolve the issue(s) before uploading once again.')
                return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

            #print('RE: ')
            #print('#'.join(fldd_ids[5:]))

            s = '#'
            #print(s.join(fldd_ids[5:]))

            Field_ids_list = s.join(fldd_ids[5:])
            Field_info_level = s.join(fldd_info_lvl[5:])
            Field_mandat_status = s.join(fldd_mandt[5:])

            vls = ''

            stdy_id_arr_exp = study_id_final.split("S_")###### Prepared Sample ID to Display
            print(stdy_id_arr_exp[0])
            exp_abbrev = stdy_id_arr_exp[0]
            print(exp_abbrev)

            # iterate through excel and display data
            for i in range(1, sh.max_row+2):
                if i >= 3:
                    row_data = list()
                    print("\n#####  #####  ###### ######\t" + str(i))
                    #print("Row ", i, " data :")
                    if sh.cell(row=i, column=1).value is not None:
                        Field_values_list = ''
                        for j in range(6, sh.max_column+1):
                            cell_obj = sh.cell(row=i, column=j)
                            Field_values_list = Field_values_list +  str(cell_obj.value) + '#'
                            #print([str(j)], cell_obj.value, end="\t")

                        Field_values_list = re.sub(r"#$", "", Field_values_list)
                        #print(Field_values_list)
                        #prj_id = sh.cell(row=i, column=1).value
                        #stdy_id = sh.cell(row=i, column=2).value


                        #stdy_id_arr1 = stdy_id.split("S_")###### Prepared Sample ID to Display
                        #print(stdy_id_arr1[0])
                        #sampl_abbrev = stdy_id_arr1[0]

                        exp_id_display = ''

                        try:
                            last_exp_id_tabl = experiments_distinct_fields.objects.all().values('Experiment_ID').order_by('-Experiment_ID')[:1]
                            print(last_exp_id_tabl.values()[0]['Experiment_ID'])
                            last_auto_gen_exp_id = last_exp_id_tabl.values()[0]['Experiment_ID']
                            exp_id_display_pre = last_auto_gen_exp_id + 10000000000 + 1
                            exp_id_display = exp_abbrev + 'E_' + str(exp_id_display_pre)
                            print(exp_id_display)
                        except:
                            exp_id_display_pre = 10000000000 + 1
                            exp_id_display = exp_abbrev + 'E_' + str(exp_id_display_pre)
                            print(exp_id_display)


                        exp_typ_id = sh.cell(row=i, column=1).value
                        print(exp_typ_id)
               
                        exp_type_id_arr = experiments_common_fields.objects.all().values('Project_ID','Study_ID','Experiment_Type_ID').filter(Experiment_Type_ID_Display=exp_typ_id)
                        print(exp_type_id_arr)

                        prj_id = exp_type_id_arr[0]['Project_ID']
                        stdy_id = exp_type_id_arr[0]['Study_ID']

                        projectaccession=prj_id
                        studyaccession=stdy_id

                        exp_typ_id_pk = exp_type_id_arr[0]['Experiment_Type_ID']

                        sampl_id = sh.cell(row=i, column=2).value
                        sample_dentifier = sh.cell(row=i, column=3).value
                        img_path = sh.cell(row=i, column=4).value
                        md5_checksum = sh.cell(row=i, column=5).value


                        '''
                        experimental_design = sh.cell(row=i, column=7).value
                        images_annotations_desc = sh.cell(row=i, column=8).value
                        instrument_name = sh.cell(row=i, column=9).value
                        instrument_type = sh.cell(row=i, column=10).value
                        instrument_manufacturer = sh.cell(row=i, column=11).value
                        instrument_model = sh.cell(row=i, column=12).value

                        '''

                        user_id = userid
                        #vls_1 = experiments_common_fields(Project_ID=prj_id) + ',' + experiments_common_fields(Project_ID=stdy_id) + ',' + experiments_common_fields(Project_ID=sampl_id) + ', '

                        ###### Insertion of data in "experiments_common_fields" table of PostgreSQL

                        ## April 12, 2024   vls_1 = experiments_common_fields.objects.create(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID=sampl_id, Sample_Identifier=sample_dentifier, images_fnm_path=img_path, images_md_checksum=md5_checksum, experimental_design=experimental_design, images_annotations_desc=images_annotations_desc, instrument_name=instrument_name, instrument_type=instrument_type, instrument_manufacturer=instrument_manufacturer, instrument_model=instrument_model, Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, user_id=userid, Experiment_ID_Display=exp_id_display)

                        sid_idf_cmbnd = sampl_id+';'+sample_dentifier
                        if sid_idf_cmbnd in sid_idf_status_arr:
                            print(sid_idf_cmbnd)
                            print(sid_idf_status_arr[sid_idf_cmbnd])
                            sid_idf_status_vl_arr = sid_idf_status_arr[sid_idf_cmbnd].split(";")
                            print(sid_idf_status_vl_arr[2])

                            if sid_idf_status_vl_arr[2] == 'NI':### New Experiments entry database submission
                                print('chk NI')
                                print(prj_id, stdy_id, sampl_id, exp_id_display, sample_dentifier, img_path, md5_checksum, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, userid, exp_typ_id)
                                vls_1 = samples_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID_Display=sampl_id).update(exp_update_status='I',exp_excel_id_id=ET_ID_final)### Update the Experiment upload status in samples_distinct_fields table

                                vls_2 = experiments_distinct_fields.objects.create(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID=sampl_id, Experiment_ID_Display=exp_id_display, Sample_Identifier=sample_dentifier, images_fnm_path=img_path, images_md_checksum=md5_checksum, Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, user_id=userid, Experiment_Type_ID=experiments_common_fields.objects.get(Experiment_Type_ID=exp_typ_id_pk))### Insert data in the experiments_distinct_fields table
                                print(prj_id, stdy_id, sampl_id, exp_id_display, sample_dentifier, img_path, md5_checksum, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, userid, exp_typ_id_pk)### Insert data in the experiments_distinct_fields table
                            elif sid_idf_status_vl_arr[2] == 'I':### Already submitted database submission
                                print(prj_id, stdy_id, sampl_id, exp_id_display, sample_dentifier, img_path, md5_checksum, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, userid, exp_typ_id)
                                vls_1 = samples_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID_Display=sampl_id).update(exp_update_status='U',exp_excel_id_id=ET_ID_final)### Update the Experiment upload status in samples_distinct_fields table

                                vls_2 = experiments_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID=sampl_id, Sample_Identifier=sample_dentifier).update(images_fnm_path=img_path, images_md_checksum=md5_checksum, Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status)### Insert data in the experiments_distinct_fields table
                            elif sid_idf_status_vl_arr[2] == 'U':### Already submitted database submission update
                                print(prj_id, stdy_id, sampl_id, exp_id_display, sample_dentifier, img_path, md5_checksum, Field_ids_list, Field_values_list, Field_info_level, Field_mandat_status, userid, exp_typ_id)
                                vls_1 = samples_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID_Display=sampl_id).update(exp_update_status='U',exp_excel_id_id=ET_ID_final)### Update the Experiment upload status in samples_distinct_fields table

                                vls_2 = experiments_distinct_fields.objects.filter(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID=sampl_id, Sample_Identifier=sample_dentifier).update(images_fnm_path=img_path, images_md_checksum=md5_checksum, Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status)### Insert data in the experiments_distinct_fields table


            arg1=ftpusername
                    # print(arg1)
            arg2=ftppassword
                    # print(arg2)
            subprocess.call(['sh', 'dir_str.sh', arg1,arg2])
            USER=ftpusername
            PROJECT=projectaccession
            STUDY=studyaccession
            print("USER" , USER)
            print("PROJECT" , PROJECT)
            print("STUDY" , STUDY)

            subprocess.call(['sh', 'userdir.sh', USER,PROJECT,STUDY])

            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
                    # print("email")
            username = SimpleLazyObject(request.user)
            email_to=request.user.email
                    # print(email_to)
            message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+email_to+""">
MIME-Version: 1.0
Content-type: text/html
Subject: IBIA FTP details for Project accession:"""+projectaccession+"""

Dear User,
<br/>
<p>This is an automatically generated email.</p>
<p>We would like to inform you that Project, Study, Samples and Experiments data, submitted by you is successfully registered in Indian
Biological Images Archive (IBIA). You should proceed with images data submission process using any FTP client such as FileZilla.
The details required for FTP-based images upload are as given below:</p>

<p>IBIA Project accession: """+projectaccession+"""</p>
<p>HOSTNAME: 14.139.42.247</p>
<p>USERNAME: """+ftpusername+"""</p>
<p>Password: """+ftppassword+"""</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""

                    # print(message)
            #smtpserver.sendmail(email_from, email_to, message)
            smtpserver.close()
            #print("mail send")

            excel_file_id_arr = excel_file_upload_download.objects.all().values('id').filter(user_id=userid,db_status='D',excel_file_nm=ex_fn).order_by('-id')

            if len(excel_file_id_arr) >= 1:
                excel_file_id_db = excel_file_id_arr.values()[0]['id']
                excel_file_id_db = excel_file_id_db + 1
                ex_fn = str(excel_file_id_db) + '_' + exp_data_file_name

            with open('media/tmp_experiment_templates_filled/'+ex_fn, 'wb+') as destination:
                for chunk in excel_file.chunks():
                    destination.write(chunk)

            excel_file_upload_download.objects.create(study_id=study_id_final, excel_file_nm=ex_fn, file_status='Uploaded', file_type='Experiment', file_path='tmp_experiment_templates_filled', user_id=userid, sample_type_id=exp_typ_id)

            messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Experiments Data.'+'Please refer to Experiment(s) for Study Accession: '+"'"+str(study_id_final)+"'") #showing a success message

            return redirect('experiment_display')


            #form_processed.save()

    else:
        s_form=SampleForm()
        #return render(request, 'file_upload1/meta_upload2.html', context)
        return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

'''
#@login_required
@csrf_exempt
def meta_form4(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = SampleForm()
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title')
    sample_fields_arr  = samples_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').filter(db_status='D')
    samples_common_fields_arr = samples_common_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_Type_ID', 'Sample_Type_ID_Display', 'Taxon_ID', 'Organism_Name', 'Source_Organ', 'Laterality', 'Source_Tissue', 'Source_Cell', 'Cell_Organelle').filter(user_id=userid, db_status='D')
    samples_distinct_fields_arr = samples_distinct_fields.objects.all().values('Sample_Type_ID_id').filter(user_id=userid).distinct()
    #print(samples_distinct_fields_arr)
    samples_distinct_fields_arr_final = []
    if len(samples_distinct_fields_arr) >= 1:
        for spl_typ_id in samples_distinct_fields_arr:
            samples_distinct_fields_arr_final.append(spl_typ_id['Sample_Type_ID_id'])
    #print(samples_distinct_fields_arr_final)
    #print(samples_common_fields_arr)
    context = {'db_data': stud_arr, 'sample_fields': sample_fields_arr, 'samples_data_browse': samples_common_fields_arr, 'samples_distinct_fields_arr_final': samples_distinct_fields_arr_final} 
    return render (request, 'file_upload1/meta_upload4.html', context)

'''

@login_required
@csrf_exempt
def meta_form4(request):
    userid = str(request.user.pk)

    # 1. Standard Data Fetching
    s_form = SampleForm()
    stud_arr = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title')

    sample_fields_arr = samples_master.objects.filter(db_status='D').values(
        'Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID'
    )

    # 2. Get the main data and convert to a list so we can modify it
    samples_qs = samples_common_fields.objects.filter(user_id=userid, db_status='D').values(
        'Project_ID', 'Study_ID', 'Sample_Type_ID', 'Sample_Type_ID_Display',
        'Taxon_ID', 'Organism_Name', 'Source_Organ', 'Laterality',
        'Source_Tissue', 'Source_Cell', 'Cell_Organelle'
    )
    samples_common_fields_list = list(samples_qs)

    # 3. Get distinct IDs and their counts
    samples_distinct_data = samples_distinct_fields.objects.filter(user_id=userid) \
        .values('Sample_Type_ID_id') \
        .annotate(row_count=Count('Sample_ID'))

    # 4. Create a lookup dictionary: { ID: Count }
    counts_dict = {item['Sample_Type_ID_id']: item['row_count'] for item in samples_distinct_data}

    # 5. Create the 'final' list for the "in" check in template
    samples_distinct_fields_arr_final = list(counts_dict.keys())

    # 6. ATTACH THE COUNT TO THE MAIN DATA LIST
    for row in samples_common_fields_list:
        # We match using Sample_Type_ID and default to 0 if not found
        row['total_rows'] = counts_dict.get(row['Sample_Type_ID'], 0)

    # 7. Update Context
    context = {
        'db_data': stud_arr,
        'sample_fields': sample_fields_arr,
        'samples_data_browse': samples_common_fields_list, # This now contains 'total_rows'
        'samples_distinct_fields_arr_final': samples_distinct_fields_arr_final
    }

    return render(request, 'file_upload1/meta_upload4.html', context)


'''
#@login_required
@csrf_exempt
def meta_form5(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = ExperimentFormFinal()
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title')
    exp_fields_arr  = experiments_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').filter(db_status='D')
    exp_common_fields_arr = experiments_common_fields.objects.all().values('Project_ID', 'Study_ID', 'Experiment_Type_ID', 'Experiment_Type_ID_Display', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_type', 'instrument_manufacturer', 'instrument_model').filter(user_id=userid,db_status='D')
    exp_distinct_fields_arr = experiments_distinct_fields.objects.all().values('Experiment_Type_ID_id').filter(user_id=userid).distinct()
    exp_distinct_fields_arr_final = []
    if len(exp_distinct_fields_arr) >= 1:
        for expt_typ_id in exp_distinct_fields_arr:
            exp_distinct_fields_arr_final.append(expt_typ_id['Experiment_Type_ID_id'])

    context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr, 'exp_data_browse': exp_common_fields_arr, 'exp_distinct_fields_arr_final': exp_distinct_fields_arr_final} 
    return render (request, 'file_upload1/meta_upload5.html', context)
'''

@login_required
@csrf_exempt
def meta_form5(request):
    userid = str(request.user.pk)

    # 1. Standard data fetching
    stud_arr = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title')
    exp_fields_arr = experiments_master.objects.filter(db_status='D').values(
        'Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID'
    )

    # 2. Get main data and convert to a list so we can attach the count later
    exp_qs = experiments_common_fields.objects.filter(user_id=userid, db_status='D').values(
        'Project_ID', 'Study_ID', 'Experiment_Type_ID', 'Experiment_Type_ID_Display',
        'experimental_design', 'images_annotations_desc', 'instrument_name',
        'instrument_type', 'instrument_manufacturer', 'instrument_model'
    )
    exp_common_fields_list = list(exp_qs)

    # 3. Get distinct IDs and their counts (Replace 'Experiment_ID' with your actual PK field if different)
    exp_distinct_data = experiments_distinct_fields.objects.filter(user_id=userid) \
        .values('Experiment_Type_ID_id') \
        .annotate(row_count=Count('Experiment_ID')) # Ensure 'Experiment_ID' exists in this model

    # 4. Create a lookup dictionary: { ID: Count }
    counts_dict = {item['Experiment_Type_ID_id']: item['row_count'] for item in exp_distinct_data}

    # 5. List for the 'in' check in template
    exp_distinct_fields_arr_final = list(counts_dict.keys())

    # 6. Attach the count directly to each row in the main data list
    for row in exp_common_fields_list:
        # Match using Experiment_Type_ID; default to 0 if not found
        row['total_rows'] = counts_dict.get(row['Experiment_Type_ID'], 0)

    context = {
        'db_data': stud_arr,
        'exp_fields': exp_fields_arr,
        'exp_data_browse': exp_common_fields_list, # Now contains 'total_rows'
        'exp_distinct_fields_arr_final': exp_distinct_fields_arr_final
    }
    return render(request, 'file_upload1/meta_upload5.html', context)

@login_required
@csrf_exempt
def run_upload(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = ExperimentFormFinal()
    user_id=str(request.user.pk)
    users_ftp_arr  = Profile.objects.filter(user_id=user_id).values('id','ftp_username', 'ftp_password', 'reviewer_status')
    context = {'db_data': users_ftp_arr} 
    return render (request, 'file_upload1/run_upload.html', context)

@login_required
@csrf_exempt
def upload_status(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = SampleForm()
    #stud_arr = experiments_common_fields.objects.all().values('Project_ID', 'Study_ID').filter(user_id=userid,image_validation_status='Unmapped').distinct()
    stud_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(user_id=userid).distinct()
    stud_valid_status_arr = experiments_distinct_fields.objects.all().values('Study_ID').filter(user_id=userid).exclude(image_validation_status='Ok').distinct()
    print(stud_valid_status_arr)
    stud_valid_status_arr_len = len(stud_valid_status_arr)
    context = {'stud_arr': stud_arr, 'stud_valid_status_arr_len': stud_valid_status_arr_len}        

    ### Code to check the images directory upload status
    if request.method=='POST' and 'upload_status' in request.POST:
        s_form = SampleForm(request.POST)         
        print(s_form.errors)       
        form_processed = s_form.save(commit=False)         

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("Form Valid, OK")            
            study_id_rw = request.POST["study_id"]  
            #print(study_id_rw)
            stdy_id_arr1 = study_id_rw.split("#")
            pid_final = stdy_id_arr1[0]
            sid = stdy_id_arr1[1]

            context['project_id'] = pid_final
            context['study_id'] = sid

            ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
            print(ftp_username_qs[0]['ftp_username'])
            ftp_user = ftp_username_qs[0]['ftp_username']
            study_dir_path = '/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'

            if not os.path.exists(study_dir_path):### Check study directory exists or not
                context['study_dir_status'] = 'STUDY_N'
                return render(request, 'file_upload1/upload_status.html', context)

            print(os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'))
            context['img_dir_nm'] = img_dir_nm = os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')

            file_path = ''
            if not img_dir_nm:### Check images directory exists or not
                context['img_dir_status'] = 'IMG_N'
                return render(request, 'file_upload1/upload_status.html', context)
            else:
                file_path = '/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'+img_dir_nm[0]+'/'

            print("Images Directory Name: " + img_dir_nm[0])

            context['img_dir_nm'] = img_dir_nm[0]
            context['size'] = size = subprocess.check_output(['du','-sh', file_path]).split()[0].decode('utf-8')
            print("Images Directory Size: " + size)

            return render(request, 'file_upload1/upload_status.html', context)
    else:
        s_form=SampleForm() 
        return render (request, 'file_upload1/upload_status.html', context)

def convert_dcm_to_jpg(base_dir, abs_path, img_base_path, fname):

    dcm_path = f"{base_dir}/{abs_path}/{img_base_path}/{fname}.dcm"
    jpg_path = f"{base_dir}/{abs_path}/{img_base_path}/ConvertedImages/{fname}.jpg"
    if not os.path.isfile(jpg_path):
        #print("Converting DICOM to JPG...")
        im = pydicom.dcmread(dcm_path, force=True)#aug 21, 2024
        
        # Manually set the TransferSyntaxUID if it's missing #aug 21, 2024
        if not hasattr(im.file_meta, 'TransferSyntaxUID'):# aug 21, 2024
            im.file_meta.TransferSyntaxUID = ImplicitVRLittleEndian # aug 21, 2024
        
        im = im.pixel_array.astype(float)
        rescaled_image = (np.maximum(im, 0) / im.max()) * 255
        final_image = np.uint8(rescaled_image)
        final_image = Image.fromarray(final_image)
        final_image.save(jpg_path)
        #print("Converted DICOM to JPG...")
        return f"{img_base_path}/ConvertedImages/{fname}.jpg"
    else:
        return f"{img_base_path}/ConvertedImages/{fname}.jpg"


def convert_svs_to_jpg(base_dir, abs_path, img_base_path, fname, thumbnail_size=(1024, 1024)):
    svs_path = f"{base_dir}/{abs_path}/{img_base_path}/{fname}.svs"
    jpg_path = f"{base_dir}/{abs_path}/{img_base_path}/ConvertedImages/{fname}.jpg"
    if os.path.exists(jpg_path):
        return f"{img_base_path}/ConvertedImages/{fname}.jpg"
    else:
        slide = openslide.OpenSlide(svs_path)
        # Generate the thumbnail
        slide_image = slide.get_thumbnail(thumbnail_size)

        # Convert to RGB if necessary
        slide_image = slide_image.convert("RGB")

        # Save the thumbnail as a JPEG
        slide_image.save(jpg_path, "JPEG")

        return f"{img_base_path}/ConvertedImages/{fname}.jpg"

@login_required
@csrf_exempt
def validation_status(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = SampleForm()
    stud_arr  = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(user_id=userid).distinct()
    context = {'stud_arr': stud_arr}

    ### Code to validate the uploaded images through MD5 Checksum values comparision
    if request.method=='POST' and 'start_validation' in request.POST:
        logger.debug("1 Validation status view called")
        s_form = SampleForm(request.POST)
        form_processed = s_form.save(commit=False)

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("testing this ", "Form Valid, OK")
            sid = study_id = request.POST["study_id"]
            images_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status').filter(user_id=userid,Study_ID=study_id,db_status='D').exclude(image_validation_status='Ok')
            #print(images_arr)
            #images_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status').filter(user_id=userid,Study_ID=study_id)

            if len(images_arr) == 0:
                messages.add_message(request, messages.SUCCESS, 'All the uploaded images are already validated for Study Id: ' + "'" + str(study_id) + "'")
                return render (request, 'file_upload1/validation_status.html', context)


            pid_final = images_arr[0]['Project_ID']

            ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
            print(ftp_username_qs[0]['ftp_username'])
            ftp_user = ftp_username_qs[0]['ftp_username']

            context['img_dir_nm'] = img_dir_nm = os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
            print(os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'))
            context['project_id'] = pid_final
            context['study_id'] = sid
            print("My test ----- Images Directory Name: " + img_dir_nm[0])

            img_file_path_abs = '/media/data/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'## Path For Image display
            context['img_file_path_abs'] = img_file_path_abs

            file_path = '/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'+img_dir_nm[0]+'/'
            file_abso_path = '/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'

            context['img_dir_nm'] = img_dir_nm[0]
            context['size'] = size = subprocess.check_output(['du','-sh', file_path]).split()[0].decode('utf-8')
            print("Images Directory Size: " + size)

            total_images = {}
            validated_images = {}
            failed_images = {}
            unmapped_images = {}

            print(images_arr)
            for img_info in images_arr:
                #print(img_info['images_fnm_path'],img_info['images_md_checksum'])
                Experiment_ID = img_info['Experiment_ID']
                Experiment_ID_Display = img_info['Experiment_ID_Display']
                images_fnm_path = img_info['images_fnm_path']
                images_md_checksum = img_info['images_md_checksum']
                image_validation_status = img_info['image_validation_status']

                images_fnm_path_full = file_abso_path+images_fnm_path
                #print(images_fnm_path_full)
                total_images[Experiment_ID_Display] = Experiment_ID

                if os.path.exists(images_fnm_path_full):## File exists in images directory
                    #print("file exists")
                    md5_cal_val = subprocess.check_output(['md5sum', images_fnm_path_full]).split()[0].decode('utf-8')
                    fl_size = subprocess.check_output(['du', '-sh', images_fnm_path_full]).split()[0].decode('utf-8')
                    #print(images_fnm_path,images_md_checksum)
                    #print(md5_val)

                    if md5_cal_val == images_md_checksum:## MD5 sum matched
                        experiments_common_fields_fr_updt = experiments_distinct_fields.objects.get(Experiment_ID=Experiment_ID)
                        experiments_common_fields_fr_updt.image_validation_status = 'Ok'
                        experiments_common_fields_fr_updt.image_file_size = fl_size
                        experiments_common_fields_fr_updt.images_md_checksum_cal = md5_cal_val
                        validated_images[Experiment_ID_Display] = Experiment_ID
                        experiments_common_fields_fr_updt.save()
                    else:## MD5 sum mismatched
                        experiments_common_fields_fr_updt = experiments_distinct_fields.objects.get(Experiment_ID=Experiment_ID)
                        experiments_common_fields_fr_updt.image_validation_status = 'Failed'
                        experiments_common_fields_fr_updt.image_file_size = fl_size
                        experiments_common_fields_fr_updt.images_md_checksum_cal = md5_cal_val
                        failed_images[Experiment_ID_Display] = Experiment_ID
                        experiments_common_fields_fr_updt.save()

                else:## File is missing in images directory
                    unmapped_images[Experiment_ID_Display] = Experiment_ID
                    experiments_common_fields_fr_updt = experiments_distinct_fields.objects.get(Experiment_ID=Experiment_ID)
                    experiments_common_fields_fr_updt.image_file_size = 'File does not exist on IBIA'
                    experiments_common_fields_fr_updt.images_md_checksum_cal = 'File does not exist on IBIA'
                    experiments_common_fields_fr_updt.save()

            updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal').filter(user_id=userid,Study_ID=study_id,db_status='D')

            ImageBasePath = ""
            if updated_images_status_arr[0]['images_fnm_path'].endswith('.dcm'):
                ImageBasePath = Path(updated_images_status_arr[0]['images_fnm_path']).parent

                OutDirPath = f"{BASE_DIR}/{img_file_path_abs}/{ImageBasePath}/ConvertedImages"
                Path(OutDirPath).mkdir(exist_ok=True)

                for i in range(len(updated_images_status_arr)):
                    # Convert DICOM to JPG and save
                    jpg_file_path = convert_dcm_to_jpg(BASE_DIR, img_file_path_abs, ImageBasePath, Path(updated_images_status_arr[i]['images_fnm_path']).stem)
                    print('Final JPG Path', jpg_file_path)
                    updated_images_status_arr[i]['jpg_fnm_path'] = jpg_file_path
                    #context['images_fnm_path'].append(jpg_file_path)  #images_arr[0]['images_fnm_path'].replace('.dcm', '.jpg') #jpg_file_path
            elif updated_images_status_arr[0]['images_fnm_path'].endswith('.svs'):
                ImageBasePath = Path(updated_images_status_arr[0]['images_fnm_path']).parent

                OutDirPath = f"{BASE_DIR}/{img_file_path_abs}/{ImageBasePath}/ConvertedImages"
                Path(OutDirPath).mkdir(exist_ok=True)

                for i in range(len(updated_images_status_arr)):
                    # Convert DICOM to JPG and save
                    jpg_file_path = convert_svs_to_jpg(BASE_DIR, img_file_path_abs, ImageBasePath, Path(updated_images_status_arr[i]['images_fnm_path']).stem)
                    print('Final JPG Path', jpg_file_path)
                    updated_images_status_arr[i]['jpg_fnm_path'] = jpg_file_path
                    #context['images_fnm_path'].append(jpg_file_path)  #images_arr[0]['images_fnm_path'].replace('.dcm', '.jpg') #jpg_file_path

            #print(context['images_fnm_path'])

            context['total_images'] = total_images
            context['total_images_cnt'] = len(total_images.keys())

            context['validated_images'] = validated_images
            context['validated_images_cnt'] = len(validated_images.keys())

            context['failed_images'] = failed_images
            context['failed_images_cnt'] = len(failed_images.keys())

            context['unmapped_images'] = unmapped_images
            context['unmapped_images_cnt'] = len(unmapped_images.keys())

            context['updated_images_status_arr'] = updated_images_status_arr

            return render (request, 'file_upload1/validation_status.html', context)

    ### Code to check the uploaded images validation status
    elif request.method=='POST' and 'validation_status' in request.POST:
        s_form = SampleForm(request.POST)
        print(s_form.errors)
        form_processed = s_form.save(commit=False)

        #need to write code to process each form in the trait and Collaborators formset
        if s_form.is_valid():
            print("Form Valid, OK")
            sid = study_id = request.POST["study_id"]

            updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal').filter(user_id=userid,Study_ID=study_id,db_status='D')

            pid_final = updated_images_status_arr[0]['Project_ID']
            sid_final = updated_images_status_arr[0]['Study_ID']
            context['Study_ID'] = sid_final

            ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
            print( "Invalid test", ftp_username_qs[0]['ftp_username'])
            ftp_user = ftp_username_qs[0]['ftp_username']

            img_file_path_abs = '/media/data/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'## Path For Image display
            context['img_file_path_abs'] = img_file_path_abs

            context['images_fnm_path'] = []

            if updated_images_status_arr[0]['images_fnm_path'].endswith('.dcm'):
                ImageBasePath = Path(updated_images_status_arr[0]['images_fnm_path']).parent

                OutDirPath = f"{BASE_DIR}/{img_file_path_abs}/{ImageBasePath}/ConvertedImages"
                Path(OutDirPath).mkdir(exist_ok=True)

                for i in range(len(updated_images_status_arr)):
                    # Convert DICOM to JPG and save
                    jpg_file_path = convert_dcm_to_jpg(BASE_DIR, img_file_path_abs, ImageBasePath, Path(updated_images_status_arr[i]['images_fnm_path']).stem)
                    print('Final JPG Path', jpg_file_path)
                    updated_images_status_arr[i]['jpg_fnm_path'] = jpg_file_path
                    #context['images_fnm_path'].append(jpg_file_path)  #images_arr[0]['images_fnm_path'].replace('.dcm', '.jpg') #jpg_file_path
            elif updated_images_status_arr[0]['images_fnm_path'].endswith('.svs'):
                ImageBasePath = Path(updated_images_status_arr[0]['images_fnm_path']).parent

                OutDirPath = f"{BASE_DIR}/{img_file_path_abs}/{ImageBasePath}/ConvertedImages"
                Path(OutDirPath).mkdir(exist_ok=True)

                for i in range(len(updated_images_status_arr)):
                    # Convert DICOM to JPG and save
                    jpg_file_path = convert_svs_to_jpg(BASE_DIR, img_file_path_abs, ImageBasePath, Path(updated_images_status_arr[i]['images_fnm_path']).stem)
                    print('Final JPG Path', jpg_file_path)
                    updated_images_status_arr[i]['jpg_fnm_path'] = jpg_file_path
                    #context['images_fnm_path'].append(jpg_file_path)  #images_arr[0]['images_fnm_path'].replace('.dcm', '.jpg') #jpg_file_path

            context['updated_images_status_arr'] = updated_images_status_arr
            return render (request, 'file_upload1/validation_status.html', context)

    else:
        s_form=SampleForm()
        return render (request, 'file_upload1/validation_status.html', context)

#Opens up page as PDF
class ViewProjectPDF(LoginRequiredMixin,View):	
    def get(self, request, *args, **kwargs):
        #have to pass the context object as a dictionary to the template
        project={'project':Project.objects.get(pk=self.kwargs['pk'])}
        pdf = render_to_pdf('file_upload1/project_view_pdf.html',project)
        return HttpResponse(pdf, content_type='application/pdf')

#@login_required #only logged in users can download stuff (can add user level permissions here, if required)
def DownloadObservationFile(request, filename):
    filepath = os.path.join(settings.MEDIA_ROOT,filename)
    return sendfile(request, filepath, mimetype='application/force-download')

#@login_required #only logged in users can download stuff (can add user level permissions here, if required)
def DownloadManual(request):
    filepath = os.path.join(settings.MEDIA_ROOT,"RPDB-manual-V-1.0.pdf")
    return sendfile(request, filepath, mimetype='application/pdf')

# Detail, Create, Update and DeleteViews here
class ProjectView(LoginRequiredMixin, DetailView):
    template_name="file_upload1/project_view.html"
    model=Project

    def get_queryset(self, **kwargs):
        return Project.objects.filter(pk=self.kwargs['pk'],user_id=self.request.user.id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.get_object()
        context['authorlist'] = project.collaborators_set.order_by('pk')  # or 'id'
        return context
    


# class CaibView(LoginRequiredMixin, TemplateView):
#     template_name = "file_upload1/caib_project_view.html"

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)

#         patient_id = self.kwargs['pk']

#         with connections['second_db'].cursor() as cursor:
#             cursor.execute("""
#                 SELECT
#                     b.patientidentifier,
#                     b.patient_gender,
#                     o.id,
#                     o.organization_name,
#                     o.location,
#                     b.project,
#                     b.marital_status,
#                     b.subcohort,
#                     pcd.clinical_stageseven,
#                     pcd.tumorepicentre,
#                     b.state,
#                     b.country
#                 FROM basline_patient_info b
#                 LEFT JOIN organizations o
#                     ON b.organization = o.organization_name
#                 LEFT JOIN patient_clinical_course_details pcd
#                     ON b.id = pcd.patient_id
#                 WHERE b.patientidentifier = %s
#             """, [patient_id])

#             context['patient'] = cursor.fetchone()

#         return context

    # def get_queryset(self, **kwargs):
    #     return Project.objects.filter(pk=self.kwargs['pk'],user_id=self.request.user.id)

    # def get_context_data(self, **kwargs):
    #     context = super().get_context_data(**kwargs)
    #     project = self.get_object()
    #     context['authorlist'] = project.collaborators_set.order_by('pk')  # or 'id'
    #     return context
    

def sample_type_info(request, styp_id):### Display Sample Records Only for Sample Type ID
    userid=str(request.user.pk)
    print(userid)
    context={}

    sample_commons_arr = samples_common_fields.objects.filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D')

    sample_details_arr = samples_distinct_fields.objects.filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D')
    pro_id_stud_id_arr  = samples_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D').distinct()
    field_ids_list_arr  = samples_distinct_fields.objects.all().values('Field_ids_list').filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D').distinct()

    samples_master_fld_id_nm  = samples_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')## Field ids and names
    
    #print(pro_id_stud_id_arr[0])
    

    samples_master_fld_id_nm_arr = {}
    customized_fld_nm_arr = {}

    for id in list(samples_master_fld_id_nm):        
        #print(id['Field_ID'],id['Field_Name'])
        fid = id['Field_ID']
        fvl = id['Field_Name']
        samples_master_fld_id_nm_arr[fid] = fvl
    
    #print(samples_master_fld_id_nm_arr)

    #print(field_ids_list_arr)
    #print(len(field_ids_list_arr))
    num_sample_rec_arr = len(sample_details_arr)

    fld_lst_pfnal_arr_unique = list()

    fld_lst_pfnal = ''

    if len(field_ids_list_arr) > 1:#### If more than one type of headers are present in a study, prepare unique list of headers
        for fld_lst in field_ids_list_arr:
            fld_lst_pfnal = fld_lst_pfnal+fld_lst
        
        fld_lst_pfnal_arr = fld_lst_pfnal.split("#")
        fld_lst_pfnal_arr_unique = list(set(fld_lst_pfnal_arr))
    else:
        fld_lst_pfnal_arr_unique = str(field_ids_list_arr[0]['Field_ids_list']).split("#")
        fld_lst_pfnal_arr_unique = list(fld_lst_pfnal_arr_unique)

    #print(len(sample_details_arr))  
    #print(samples_master_fld_id_nm_arr.keys())
    #print(fld_lst_pfnal_arr_unique)

    ### Table Headers Preparation
    for fld_id in fld_lst_pfnal_arr_unique:##### User submitted fields list preparation
        for k,v in samples_master_fld_id_nm_arr.items():            
            if fld_id != 'P' and fld_id != 'S' and fld_id != 'SMT':                
                if int(fld_id) == int(k):
                    #print(fld_id,k)
                    customized_fld_nm_arr[fld_id] = samples_master_fld_id_nm_arr[k]

    
    #### Table Values Preparation
    sample_ids_with_fld_codes_values = {}
    sample_ids_display = {}
    fld_cdes_vals = ''
    j = 0
    for sele in sample_details_arr:
        #print(sele.Sample_ID_Display,sele.Field_ids_list,sele.Field_values_list)
        smpl_id = sele.Sample_ID_Display
        sample_ids_display[smpl_id] = smpl_id

        Field_ids_list_dic = str(sele.Field_ids_list).split("#")
        Field_values_list_dic = str(sele.Field_values_list).split("#")

        if len(Field_ids_list_dic) == len(Field_values_list_dic):
            i = 0
            while i < len(Field_ids_list_dic):
                #print(Field_ids_list_dic[i],Field_values_list_dic[i])
                f_code = Field_ids_list_dic[i]
                f_val = Field_values_list_dic[i]
                i = i +1                
                
                k_f_code = smpl_id+'#'+f_code
                sample_ids_with_fld_codes_values[k_f_code] = f_val            
        
    #print(sample_ids_with_fld_codes_values)## Checked stored data values

    #print(customized_fld_nm_arr)### Headers prepared for table
    context = {
            'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values, 'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_commons_arr': sample_commons_arr
    }
    return render (request, 'file_upload1/sample_type_info.html', context)

def sample_type_info_l(request, styp_id):### Display Sample Records Only for Sample Type ID
    userid=str(request.user.pk)
    print(userid)
    context={}

    sample_commons_arr = samples_common_fields.objects.filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D')

    sample_details_arr = samples_distinct_fields.objects.filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D')
    pro_id_stud_id_arr  = samples_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D').distinct()
    field_ids_list_arr  = samples_distinct_fields.objects.all().values('Field_ids_list').filter(Sample_Type_ID=styp_id,user_id=userid, db_status='D').distinct()

    samples_master_fld_id_nm  = samples_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')## Field ids and names
    
    #print(pro_id_stud_id_arr[0])
    

    samples_master_fld_id_nm_arr = {}
    customized_fld_nm_arr = {}

    for id in list(samples_master_fld_id_nm):        
        #print(id['Field_ID'],id['Field_Name'])
        fid = id['Field_ID']
        fvl = id['Field_Name']
        samples_master_fld_id_nm_arr[fid] = fvl
    
    #print(samples_master_fld_id_nm_arr)

    #print(field_ids_list_arr)
    #print(len(field_ids_list_arr))
    num_sample_rec_arr = len(sample_details_arr)

    fld_lst_pfnal_arr_unique = list()

    fld_lst_pfnal = ''

    if len(field_ids_list_arr) > 1:#### If more than one type of headers are present in a study, prepare unique list of headers
        for fld_lst in field_ids_list_arr:
            fld_lst_pfnal = fld_lst_pfnal+fld_lst
        
        fld_lst_pfnal_arr = fld_lst_pfnal.split("#")
        fld_lst_pfnal_arr_unique = list(set(fld_lst_pfnal_arr))
    else:
        fld_lst_pfnal_arr_unique = str(field_ids_list_arr[0]['Field_ids_list']).split("#")
        fld_lst_pfnal_arr_unique = list(fld_lst_pfnal_arr_unique)

    #print(len(sample_details_arr))  
    #print(samples_master_fld_id_nm_arr.keys())
    #print(fld_lst_pfnal_arr_unique)

    ### Table Headers Preparation
    for fld_id in fld_lst_pfnal_arr_unique:##### User submitted fields list preparation
        for k,v in samples_master_fld_id_nm_arr.items():            
            if fld_id != 'P' and fld_id != 'S' and fld_id != 'SMT':                
                if int(fld_id) == int(k):
                    #print(fld_id,k)
                    customized_fld_nm_arr[fld_id] = samples_master_fld_id_nm_arr[k]

    
    #### Table Values Preparation
    sample_ids_with_fld_codes_values = {}
    sample_ids_display = {}
    fld_cdes_vals = ''
    j = 0
    for sele in sample_details_arr:
        #print(sele.Sample_ID_Display,sele.Field_ids_list,sele.Field_values_list)
        smpl_id = sele.Sample_ID_Display
        sample_ids_display[smpl_id] = smpl_id

        Field_ids_list_dic = str(sele.Field_ids_list).split("#")
        Field_values_list_dic = str(sele.Field_values_list).split("#")

        if len(Field_ids_list_dic) == len(Field_values_list_dic):
            i = 0
            while i < len(Field_ids_list_dic):
                #print(Field_ids_list_dic[i],Field_values_list_dic[i])
                f_code = Field_ids_list_dic[i]
                f_val = Field_values_list_dic[i]
                i = i +1                
                
                k_f_code = smpl_id+'#'+f_code
                sample_ids_with_fld_codes_values[k_f_code] = f_val         

    page = request.GET.get('page', 1)
    paginator = Paginator(list(sample_ids_display.items()), 20) 

    # Correctly retrieve the page number from the request
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    print(paginator.num_pages)

    # Get the total number of pages
    total_pages = paginator.num_pages

    # Determine the range of pages to display (1 to 10, or the range near the current page)
    if total_pages > 10:
        if page_obj.number <= 5:  # If current page is near the beginning
            page_range = range(1, 11)
        elif page_obj.number >= total_pages - 5:  # If current page is near the end
            page_range = range(total_pages - 9, total_pages + 1)
        else:  # If current page is in the middle
            page_range = range(page_obj.number - 4, page_obj.number + 5)
    else:
        page_range = range(1, total_pages + 1)

    # Prepare context data to render the template
    context = {
        'styp_id': styp_id,
        'page_obj':page_obj,
        'page_range':page_range,
        'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values, 'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_commons_arr': sample_commons_arr
    }

    # Render the template
    return render(request, 'file_upload1/sample_type_info_l.html', context)
        
def download_samples_excel(request, styp_id):
    userid = str(request.user.pk)
    
    # --- 1. REUSE YOUR DATA LOGIC (Copy from your existing view) ---
    sample_details_arr = samples_distinct_fields.objects.filter(Sample_Type_ID=styp_id, user_id=userid, db_status='D')
    field_ids_list_arr = samples_distinct_fields.objects.all().values('Field_ids_list').filter(Sample_Type_ID=styp_id, user_id=userid, db_status='D').distinct()
    samples_master_fld_id_nm = samples_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')
    
    samples_master_fld_id_nm_arr = {id['Field_ID']: id['Field_Name'] for id in samples_master_fld_id_nm}
    
    # Prepare Headers (customized_fld_nm_arr)
    fld_lst_pfnal = ''
    for fld_lst in field_ids_list_arr:
        fld_lst_pfnal += fld_lst['Field_ids_list']
    fld_lst_pfnal_arr_unique = list(set(fld_lst_pfnal.split("#")))

    customized_fld_nm_arr = {}
    for fld_id in fld_lst_pfnal_arr_unique:
        if fld_id not in ['P', 'S', 'SMT'] and fld_id.isdigit():
            if int(fld_id) in samples_master_fld_id_nm_arr:
                customized_fld_nm_arr[fld_id] = samples_master_fld_id_nm_arr[int(fld_id)]

    # --- 2. PREPARE EXCEL RESPONSE ---
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = f'attachment; filename="Sample_Type_{styp_id}.xls"'
    
    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Samples')

    # Style for headers
    header_style = xlwt.XFStyle()
    header_style.font.bold = True

    # Write Header Row
    ws.write(0, 0, 'Sample ID', header_style)
    col_num = 1
    # We store the order of field IDs to match values correctly later
    fld_order = []
    for fld_id, fld_name in customized_fld_nm_arr.items():
        ws.write(0, col_num, fld_name, header_style)
        fld_order.append(fld_id)
        col_num += 1

    # Write Data Rows
    row_num = 1
    for sele in sample_details_arr:
        smpl_id = sele.Sample_ID_Display
        ws.write(row_num, 0, smpl_id)

        # Parse the field IDs and values for this specific row
        ids_dic = str(sele.Field_ids_list).split("#")
        vals_dic = str(sele.Field_values_list).split("#")
        val_map = dict(zip(ids_dic, vals_dic))

        # Fill in the columns based on the header order
        for col_idx, f_id in enumerate(fld_order, start=1):
            ws.write(row_num, col_idx, val_map.get(f_id, "N/A"))
        
        row_num += 1

    wb.save(response)
    return response

############################################
##### Experiment Type Details Code #########
############################################

def exp_type_info(request, exp_typ_id):### Display Sample Records for Study ID (A part of Display Full Records)
    userid=str(request.user.pk)
    print(userid)
    context={}


    experiments_common_arr = experiments_common_fields.objects.filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D')

    experiments_details_arr = experiments_distinct_fields.objects.filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D')
    pro_id_stud_id_arr  = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D').distinct()
    exp_field_ids_list_arr  = experiments_distinct_fields.objects.all().values('Field_ids_list').filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D').distinct()

    experiments_master_fld_id_nm  = experiments_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')## Field ids and names
    
    #print(pro_id_stud_id_arr[0])
    
    experiments_master_fld_id_nm_arr = {}
    exp_customized_fld_nm_arr = {}

    for id in list(experiments_master_fld_id_nm):        
        #print(id['Field_ID'],id['Field_Name'])
        fid = id['Field_ID']
        fvl = id['Field_Name']
        experiments_master_fld_id_nm_arr[fid] = fvl
    
    #print(experiments_master_fld_id_nm_arr)

    #print(exp_field_ids_list_arr)
    #print(len(exp_field_ids_list_arr))
    exp_num_sample_rec_arr = len(experiments_details_arr)

    exp_fld_lst_pfnal_arr_unique = list()

    exp_fld_lst_pfnal = ''

    print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
    if len(exp_field_ids_list_arr) > 1:#### If more than one type of headers are present in a study, prepare unique list of headers
        for fld_lst in exp_field_ids_list_arr:
            exp_fld_lst_pfnal = exp_fld_lst_pfnal+str(fld_lst['Field_ids_list'])+'#'
        
        #print(exp_fld_lst_pfnal)
        exp_fld_lst_pfnal_arr = exp_fld_lst_pfnal.split("#")
        exp_fld_lst_pfnal_arr_unique = list(filter(None, exp_fld_lst_pfnal_arr))
        #print(exp_fld_lst_pfnal_arr_unique)
    else:
        exp_fld_lst_pfnal_arr_unique = str(exp_field_ids_list_arr[0]['Field_ids_list']).split("#")
        exp_fld_lst_pfnal_arr_unique = list(filter(None, exp_fld_lst_pfnal_arr_unique))

    print('Total Records: ',len(experiments_details_arr))  
    #print(experiments_master_fld_id_nm_arr.keys())
    #print(exp_fld_lst_pfnal_arr_unique)

    ### Table Headers Preparation
    for fld_id in exp_fld_lst_pfnal_arr_unique:##### User submitted fields list preparation
        for k,v in experiments_master_fld_id_nm_arr.items():            
            if fld_id != 'P' and fld_id != 'S' and fld_id != 'SM' and fld_id != 'SI' and fld_id != 'IFN' and fld_id != 'MD':                
                #print(type(fld_id))
                #print(fld_id,k)
                if int(fld_id) == int(k):
                    #print(fld_id,k)
                    exp_customized_fld_nm_arr[fld_id] = experiments_master_fld_id_nm_arr[k]
    
    #### Table Values Preparation
    exp_ids_with_fld_codes_values = {}
    exp_ids_display = {}
    fld_cdes_vals = ''
    j = 0
    for sele in experiments_details_arr:
        #print(sele.Experiment_ID_Display,sele.Field_ids_list,sele.Field_values_list)
        exp_id = sele.Experiment_ID_Display
        exp_ids_display[exp_id] = exp_id

        exp_field_ids_list_dic = str(sele.Field_ids_list).split("#")
        exp_field_values_list_dic = str(sele.Field_values_list).split("#")
        
        if len(exp_field_ids_list_dic) == len(exp_field_values_list_dic):
            i = 0
            while i < len(exp_field_ids_list_dic):
                #print(exp_field_ids_list_dic[i],exp_field_values_list_dic[i])
                f_code = exp_field_ids_list_dic[i]
                f_val = exp_field_values_list_dic[i]
                i = i +1        
                
                k_f_code = exp_id+'#'+f_code
                exp_ids_with_fld_codes_values[k_f_code] = f_val            
        
    #print(exp_ids_with_fld_codes_values)## Checked stored data values

    #print(exp_customized_fld_nm_arr)### Headers prepared for table

    context = {
            'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'experiments_common_arr': experiments_common_arr
    }
    return render (request, 'file_upload1/exp_type_info.html', context)

def exp_type_info_l(request, exp_typ_id):### Display Sample Records for Study ID (A part of Display Full Records)
    userid=str(request.user.pk)
    print(userid)
    context={}


    experiments_common_arr = experiments_common_fields.objects.filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D')

    experiments_details_arr = experiments_distinct_fields.objects.filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D')
    pro_id_stud_id_arr  = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D').distinct()
    exp_field_ids_list_arr  = experiments_distinct_fields.objects.all().values('Field_ids_list').filter(Experiment_Type_ID=exp_typ_id,user_id=userid, db_status='D').distinct()

    experiments_master_fld_id_nm  = experiments_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')## Field ids and names

    #print(pro_id_stud_id_arr[0])

    experiments_master_fld_id_nm_arr = {}
    exp_customized_fld_nm_arr = {}

    for id in list(experiments_master_fld_id_nm):
        #print(id['Field_ID'],id['Field_Name'])
        fid = id['Field_ID']
        fvl = id['Field_Name']
        experiments_master_fld_id_nm_arr[fid] = fvl

    #print(experiments_master_fld_id_nm_arr)

    #print(exp_field_ids_list_arr)
    #print(len(exp_field_ids_list_arr))
    exp_num_sample_rec_arr = len(experiments_details_arr)

    exp_fld_lst_pfnal_arr_unique = list()

    exp_fld_lst_pfnal = ''

    print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
    if len(exp_field_ids_list_arr) > 1:#### If more than one type of headers are present in a study, prepare unique list of headers
        for fld_lst in exp_field_ids_list_arr:
            exp_fld_lst_pfnal = exp_fld_lst_pfnal+str(fld_lst['Field_ids_list'])+'#'

        #print(exp_fld_lst_pfnal)
        exp_fld_lst_pfnal_arr = exp_fld_lst_pfnal.split("#")
        exp_fld_lst_pfnal_arr_unique = list(filter(None, exp_fld_lst_pfnal_arr))
        #print(exp_fld_lst_pfnal_arr_unique)
    else:
        exp_fld_lst_pfnal_arr_unique = str(exp_field_ids_list_arr[0]['Field_ids_list']).split("#")
        exp_fld_lst_pfnal_arr_unique = list(filter(None, exp_fld_lst_pfnal_arr_unique))

    print('Total Records: ',len(experiments_details_arr))
    #print(experiments_master_fld_id_nm_arr.keys())
    #print(exp_fld_lst_pfnal_arr_unique)

    ### Table Headers Preparation
    for fld_id in exp_fld_lst_pfnal_arr_unique:##### User submitted fields list preparation
        for k,v in experiments_master_fld_id_nm_arr.items():
            if fld_id != 'P' and fld_id != 'S' and fld_id != 'SM' and fld_id != 'SI' and fld_id != 'IFN' and fld_id != 'MD':
                #print(type(fld_id))
                #print(fld_id,k)
                if int(fld_id) == int(k):
                    #print(fld_id,k)
                    exp_customized_fld_nm_arr[fld_id] = experiments_master_fld_id_nm_arr[k]

    #### Table Values Preparation
    exp_ids_with_fld_codes_values = {}
    exp_ids_display = {}
    fld_cdes_vals = ''
    j = 0
    for sele in experiments_details_arr:
        #print(sele.Experiment_ID_Display,sele.Field_ids_list,sele.Field_values_list)
        exp_id = sele.Experiment_ID_Display
        exp_ids_display[exp_id] = exp_id

        exp_field_ids_list_dic = str(sele.Field_ids_list).split("#")
        exp_field_values_list_dic = str(sele.Field_values_list).split("#")

        if len(exp_field_ids_list_dic) == len(exp_field_values_list_dic):
            i = 0
            while i < len(exp_field_ids_list_dic):
                #print(exp_field_ids_list_dic[i],exp_field_values_list_dic[i])
                f_code = exp_field_ids_list_dic[i]
                f_val = exp_field_values_list_dic[i]
                i = i +1

                k_f_code = exp_id+'#'+f_code
                exp_ids_with_fld_codes_values[k_f_code] = f_val

    #print(exp_ids_with_fld_codes_values)## Checked stored data values

    #print(exp_customized_fld_nm_arr)### Headers prepared for table
    page = request.GET.get('page', 1)
    paginator = Paginator(list(exp_ids_display.items()), 20)

    # Correctly retrieve the page number from the request
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    print(paginator.num_pages)

    # Get the total number of pages
    total_pages = paginator.num_pages

    # Determine the range of pages to display (1 to 10, or the range near the current page)
    if total_pages > 10:
        if page_obj.number <= 5:  # If current page is near the beginning
            page_range = range(1, 11)
        elif page_obj.number >= total_pages - 5:  # If current page is near the end
            page_range = range(total_pages - 9, total_pages + 1)
        else:  # If current page is in the middle
            page_range = range(page_obj.number - 4, page_obj.number + 5)
    else:
        page_range = range(1, total_pages + 1)

    # Prepare context data to render the template
    context = {
        'exp_typ_id': exp_typ_id,
        'page_obj':page_obj,
        'page_range':page_range,
        'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'experiments_common_arr': experiments_common_arr
    }

    # context = {
    #         'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'experiments_common_arr': experiments_common_arr
    # }
    return render (request, 'file_upload1/exp_type_info_l.html', context)



def download_exp_excel(request, exp_typ_id):
    userid = str(request.user.pk)

    # 1. Fetch all records (No pagination)
    experiments_details_arr = experiments_distinct_fields.objects.filter(
        Experiment_Type_ID=exp_typ_id, user_id=userid, db_status='D'
    )

    # 2. Replicate Header Logic
    # Get master field names
    experiments_master_fld_id_nm = experiments_master.objects.filter(db_status='D').values('Field_ID', 'Field_Name')
    fld_name_map = {item['Field_ID']: item['Field_Name'] for item in experiments_master_fld_id_nm}

    # Determine unique fields for this experiment type
    distinct_fields_qs = experiments_distinct_fields.objects.filter(
        Experiment_Type_ID=exp_typ_id, user_id=userid, db_status='D'
    ).values_list('Field_ids_list', flat=True).distinct()

    unique_fld_ids = set()
    for fld_string in distinct_fields_qs:
        unique_fld_ids.update(str(fld_string).split("#"))

    # Prepare headers (excluding your specific codes)
    ordered_fld_ids = []
    customized_headers = []
    exclude_list = ['P', 'S', 'SM', 'SI', 'IFN', 'MD']

    for f_id in sorted(list(filter(None, unique_fld_ids))):
        if f_id not in exclude_list and f_id.isdigit():
            int_id = int(f_id)
            if int_id in fld_name_map:
                ordered_fld_ids.append(f_id)
                customized_headers.append(fld_name_map[int_id])

    # 3. Setup Response
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = f'attachment; filename="Experiments_{exp_typ_id}.xls"'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Experiments')
    header_style = xlwt.XFStyle()
    header_style.font.bold = True

    # Write Headers to Row 0
    ws.write(0, 0, 'Experiment ID', header_style)
    for col_num, header_text in enumerate(customized_headers, start=1):
        ws.write(0, col_num, header_text, header_style)

    # 4. Write Rows
    for row_num, sele in enumerate(experiments_details_arr, start=1):
        ws.write(row_num, 0, sele.Experiment_ID_Display)

        row_ids = str(sele.Field_ids_list).split("#")
        row_vals = str(sele.Field_values_list).split("#")
        val_lookup = dict(zip(row_ids, row_vals))

        for col_idx, f_id in enumerate(ordered_fld_ids, start=1):
            ws.write(row_num, col_idx, val_lookup.get(f_id, "N/A"))

    wb.save(response)
    return response

def study_details(request, study_id):### Display Sample Records for Study ID (A part of Display Full Records)
    userid_login = int(request.user.pk)
    role_id = int(request.user.profile.group_id)
    #print(role_id)
    #print(userid)
    context={}

    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = userid_db = updated_images_status_arr[0]['user_id']

    stdy_credentials_arr = Study.objects.all().values().filter(study_id=sid)
    #print(len(stdy_credentials_arr))
    #print('L',userid_login)
    #print('DB',userid_db)

    if len(stdy_credentials_arr) >= 1:
        licence_type = stdy_credentials_arr[0]['licence_type']
        if role_id == 3: #### For Data Curator Role 
            sid = study_id
        elif licence_type == 'MA' and not userid_login == userid_db:
            #print('Login mismatch')
            return redirect('studybrowse')
    else:
            return redirect('studybrowse')


    ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
    print(ftp_username_qs[0]['ftp_username'])
    ftp_user = ftp_username_qs[0]['ftp_username']

    img_file_path_abs = '/media/data/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'## Path For Image display

    #print(img_file_path_abs)

    #context['img_file_path_abs'] = img_file_path_abs

    #################################
    # Images Absolute Path Code End
    #################################

    sample_details_arr = samples_distinct_fields.objects.all().values('Project_ID','Sample_ID_Display','Sample_Type_ID','Field_ids_list','Field_values_list').filter(Study_ID=study_id,user_id=userid,db_status='D')
    sample_type_details_arr = samples_common_fields.objects.all().values('Project_ID','Study_ID','Sample_Type_ID','Sample_Type_ID_Display','Organism_Name','Taxon_ID','Source_Organ','Laterality','Source_Tissue','Source_Cell','Cell_Organelle').filter(Study_ID=study_id,user_id=userid,db_status='D')
    pro_id_stud_id_arr  = samples_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()
    field_ids_list_arr  = samples_distinct_fields.objects.all().values('Field_ids_list').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()

    samples_master_fld_id_nm  = samples_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')### Field ids and names

    proj_ky = sample_details_arr[0]['Project_ID']

    proj_details_arr = Project.objects.all().values().filter(project_id=proj_ky)
    proj_pky = proj_details_arr[0]['id']
    print(proj_pky)

    collaborators_arr = Collaborators.objects.all().values().filter(project_id=proj_pky, db_status='D').order_by('id')

    print(collaborators_arr)

    stdy_details_arr = Study.objects.select_related('project').all().values().filter(project_id=proj_pky,study_id=study_id)

    img_typ_arr = {}
    imaging_types_details_arr = imaging_types.objects.all().values()

    if len(imaging_types_details_arr) >= 1:
        for img_arr in imaging_types_details_arr:
            img_id = img_arr['Imaging_Type_ID']
            img_nm = img_arr['Imaging_Type']
            img_typ_arr[img_id] = img_nm

    #print(img_typ_arr)
    
    #print(pro_id_stud_id_arr[0])
    

    samples_master_fld_id_nm_arr = {}
    customized_fld_nm_arr = {}
    sid_styp_arr = {}

    if len(sample_type_details_arr) >= 1:
        for styp_arr in sample_type_details_arr:
            stpid = styp_arr['Sample_Type_ID']
            stpid_disp = styp_arr['Sample_Type_ID_Display']
            sid_styp_arr[stpid] = stpid_disp

    #print(sid_styp_arr)

    for id in list(samples_master_fld_id_nm):        
        #print(id['Field_ID'],id['Field_Name'])
        fid = id['Field_ID']
        fvl = id['Field_Name']
        samples_master_fld_id_nm_arr[fid] = fvl
    
    #print(samples_master_fld_id_nm_arr)

    #print(field_ids_list_arr)
    #print(len(field_ids_list_arr))
    num_sample_rec_arr = len(sample_details_arr)

    fld_lst_pfnal_arr_unique = list()

    fld_lst_pfnal = ''

    if len(field_ids_list_arr) > 1:#### If more than one type of headers are present in a study, prepare unique list of headers
        for fld_lst in field_ids_list_arr:
            fld_lst_pfnal = fld_lst_pfnal+fld_lst
        
        fld_lst_pfnal_arr = fld_lst_pfnal.split("#")
        fld_lst_pfnal_arr_unique = list(set(fld_lst_pfnal_arr))
    else:
        fld_lst_pfnal_arr_unique = str(field_ids_list_arr[0]['Field_ids_list']).split("#")
        fld_lst_pfnal_arr_unique = list(fld_lst_pfnal_arr_unique)

    #print(len(sample_details_arr))  
    #print(samples_master_fld_id_nm_arr.keys())
    #print(fld_lst_pfnal_arr_unique)
    #print(sample_details_arr)

    ### Table Headers Preparation
    for fld_id in fld_lst_pfnal_arr_unique:##### User submitted fields list preparation
        for k,v in samples_master_fld_id_nm_arr.items():            
            if fld_id != 'P' and fld_id != 'S' and fld_id != 'SMT':                
                if int(fld_id) == int(k):
                    #print(fld_id,k)
                    customized_fld_nm_arr[fld_id] = samples_master_fld_id_nm_arr[k]

    
    #### Table Values Preparation
    sample_ids_with_fld_codes_values = {}
    sample_ids_display = {}
    fld_cdes_vals = ''
    j = 0
    for sele in sample_details_arr:
        #print(sele.Sample_ID_Display,sele.Field_ids_list,sele.Field_values_list)
        smpl_id = sele['Sample_ID_Display']
        smpl_typp_id = sele['Sample_Type_ID']
        #print(smpl_typp_id)
        sample_ids_display[smpl_id] = sid_styp_arr[smpl_typp_id]

        Field_ids_list_dic = str(sele['Field_ids_list']).split("#")
        Field_values_list_dic = str(sele['Field_values_list']).split("#")

        if len(Field_ids_list_dic) == len(Field_values_list_dic):
            i = 0
            while i < len(Field_ids_list_dic):
                #print(Field_ids_list_dic[i],Field_values_list_dic[i])
                f_code = Field_ids_list_dic[i]
                f_val = Field_values_list_dic[i]
                i = i +1                
                
                k_f_code = smpl_id+'#'+f_code
                sample_ids_with_fld_codes_values[k_f_code] = f_val            
        
    #print(sample_ids_with_fld_codes_values)## Checked stored data values

    #print(customized_fld_nm_arr)### Headers prepared for table    

#######################################
##### Experiment Details Code #########
#######################################

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D')
    experiments_type_details_arr = experiments_common_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D')
    pro_id_stud_id_arr  = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()
    exp_field_ids_list_arr  = experiments_distinct_fields.objects.all().values('Field_ids_list').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()

    experiments_master_fld_id_nm  = experiments_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')## Field ids and names
    
    #print(pro_id_stud_id_arr[0])
    

    experiments_master_fld_id_nm_arr = {}
    exp_customized_fld_nm_arr = {}
    exp_typ_id_pk_disp_arr = {}

    if len(experiments_type_details_arr) >= 1:
        for exp_pk_disp_arr in experiments_type_details_arr:
            k = exp_pk_disp_arr.Experiment_Type_ID
            exp_typ_id_pk_disp_arr[k] = exp_pk_disp_arr.Experiment_Type_ID_Display

    #print(exp_typ_id_pk_disp_arr)

    for id in list(experiments_master_fld_id_nm):        
        #print(id['Field_ID'],id['Field_Name'])
        fid = id['Field_ID']
        fvl = id['Field_Name']
        experiments_master_fld_id_nm_arr[fid] = fvl
    
    #print(experiments_master_fld_id_nm_arr)

    #print(exp_field_ids_list_arr)
    #print(len(exp_field_ids_list_arr))
    exp_num_sample_rec_arr = len(experiments_details_arr)

    exp_fld_lst_pfnal_arr_unique = list()

    exp_fld_lst_pfnal = ''

    print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
    if len(exp_field_ids_list_arr) > 1:#### If more than one type of headers are present in a study, prepare unique list of headers
        for fld_lst in exp_field_ids_list_arr:
            exp_fld_lst_pfnal = exp_fld_lst_pfnal+str(fld_lst['Field_ids_list'])+'#'
        
        #print(exp_fld_lst_pfnal)
        exp_fld_lst_pfnal_arr = exp_fld_lst_pfnal.split("#")
        exp_fld_lst_pfnal_arr_unique = list(filter(None, exp_fld_lst_pfnal_arr))
        #print(exp_fld_lst_pfnal_arr_unique)
    else:
        exp_fld_lst_pfnal_arr_unique = str(exp_field_ids_list_arr[0]['Field_ids_list']).split("#")
        exp_fld_lst_pfnal_arr_unique = list(filter(None, exp_fld_lst_pfnal_arr_unique))

    print('Total Records: ',len(experiments_details_arr))  
    #print(experiments_master_fld_id_nm_arr.keys())
    #print(exp_fld_lst_pfnal_arr_unique)

    ### Table Headers Preparation
    for fld_id in exp_fld_lst_pfnal_arr_unique:##### User submitted fields list preparation
        for k,v in experiments_master_fld_id_nm_arr.items():            
            if fld_id != 'P' and fld_id != 'S' and fld_id != 'SM' and fld_id != 'SI' and fld_id != 'IFN' and fld_id != 'MD':                
                #print(type(fld_id))
                #print(fld_id,k)
                if int(fld_id) == int(k):
                    #print(fld_id,k)
                    exp_customized_fld_nm_arr[fld_id] = experiments_master_fld_id_nm_arr[k]
    
    #### Table Values Preparation
    exp_ids_with_fld_codes_values = {}
    exp_ids_display = {}
    exp_ids_display_2 = {}
    fld_cdes_vals = ''
    j = 0
    for sele in experiments_details_arr:
        #print(sele.Experiment_ID_Display,sele.Field_ids_list,sele.Field_values_list)
        exp_id = sele.Experiment_ID_Display
        exp_typ_id = sele.Experiment_Type_ID_id
        smpll_id = sele.Sample_ID
        exp_ids_display[exp_id] = smpll_id
        exp_ids_display_2[exp_id] = exp_typ_id_pk_disp_arr[exp_typ_id]

        exp_field_ids_list_dic = str(sele.Field_ids_list).split("#")
        exp_field_values_list_dic = str(sele.Field_values_list).split("#")
        
        if len(exp_field_ids_list_dic) == len(exp_field_values_list_dic):
            i = 0
            while i < len(exp_field_ids_list_dic):
                #print(exp_field_ids_list_dic[i],exp_field_values_list_dic[i])
                f_code = exp_field_ids_list_dic[i]
                f_val = exp_field_values_list_dic[i]
                i = i +1        
                
                k_f_code = exp_id+'#'+f_code
                exp_ids_with_fld_codes_values[k_f_code] = f_val            
        
    #print(exp_ids_with_fld_codes_values)## Checked stored data values

    #print(exp_customized_fld_nm_arr)### Headers prepared for table
    #print(exp_ids_display_2)

    context = {
            'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values, 'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr, 'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2, 'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr, 'experiments_details_arr_2': experiments_details_arr_2, 'img_file_path_abs': img_file_path_abs
    }
    return render (request, 'file_upload1/study_details.html', context)

# def projectViewHome(request, pk):
#     project = Project.objects.filter(id=pk).order_by('id')
#     # print(nmrdescription)
#     # msdescription = get_object_or_404(MSDescription, study_id=pk).order_by('id')
#     if project:
#         return render(request, 'project_view.html', {'project': project[0]})
#     else:
        
#         return render(request, 'project_view.html', {'project': None})

class StudyView(LoginRequiredMixin, DetailView):
    template_name="file_upload1/study_view.html"
    model=Study

    def get_queryset(self, **kwargs):
        return Study.objects.filter(pk=self.kwargs['pk'],user_id=self.request.user.id)
    
@login_required
@csrf_exempt
def createAdminMasterTable(request):
    print(dict(request.POST))
    userid=str(request.user.pk)
    print(userid)
    if request.method == 'POST':
        form = AdminMasterTableForm(request.POST)
        if form.is_valid():
            typevalue = request.POST['Type']
            imagetype = request.POST['Imaging_Type_ID']
            names = request.POST.getlist('Name')  # Assuming 'Name' field is submitted as a list

            # Create a list to hold the model instances
            instances = []

            # Iterate through the list of names
            for namevalue in names:
                print(typevalue)
                print(namevalue)

                # Create a new form instance for each row of data
                form = AdminMasterTableForm(request.POST)
                if form.is_valid():
                    instance = form.save(commit=False)
                    instance.user = request.user
                    instance.Type = typevalue
                    instance.Imaging_Type_ID_id = imagetype
                    instance.Name = namevalue
                    instance.status='Pending'
                    instance.excel_file='NA'
                    instance.excel_filename='NA'
                    instances.append(instance)

        # Bulk create the instances in the database
            AdminMasterTable.objects.bulk_create(instances)
      
        smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.ehlo()
        smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
        #    print("email") 
        username = SimpleLazyObject(request.user)
        email_to=['ibiasupport@ibdc.rcb.res.in','mayuri.jain@ibdc.rcb.res.in']
        email_cc=request.user.email
        message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+", ".join(email_to)+""">
Cc: CC Person <"""+email_cc+""">
MIME-Version: 1.0
Content-type: text/html
Subject: Admin Master Entry from user:"""+email_cc+"""

Dear Admin,
<br/>
<p>This is an automatically generated email.</p>

<p>Type Selected Value is: """+typevalue+"""</p>
<p>Image Type is: """+imagetype+"""</p>
<p>Please Process the request</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""

        print(message)
        #smtpserver.sendmail(email_from, email_to + [email_cc], message)
        smtpserver.close()
        #print("mail send")
        messages.add_message(request, messages.SUCCESS, 'Successfully Send Email to Admin') #showing a success message

        return redirect('dashboard')
    else:
        form = AdminMasterTableForm()

    return render(request,'file_upload1/AdminMasterTable.html',{'form': form})
    
@login_required
@csrf_exempt
def SampleListView(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
    context={}    
    userid=str(request.user.pk)
    print(userid)
    SampleMaster_list=samples_master.objects.all().order_by('Field_Name').filter(db_status='D')
    # gen_excel_files_arr  = sample_excel_file_upload_download.objects.values('study_id', 'sample_excel_file_nm', 'file_status').filter(user_id=userid)

    context = {'SampleMaster_list': SampleMaster_list}
    return render (request, 'file_upload1/sample_list_view.html', context)

@login_required
@csrf_exempt
def MasterListView(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
    context={}    
    userid=str(request.user.pk)
    print(userid)
    ExperimantMaster_list = experiments_master.objects.all().filter(db_status='D').order_by('Field_Name')
    # gen_excel_files_arr  = sample_excel_file_upload_download.objects.values('study_id', 'sample_excel_file_nm', 'file_status').filter(user_id=userid)

    context = {'ExperimantMaster_list': ExperimantMaster_list}
    return render (request, 'file_upload1/experiment_list_view.html', context)

@login_required
@csrf_exempt
def InstrumentsMasterListView(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
    context={}    
    userid=str(request.user.pk)
    print(userid)

    if request.method == 'POST':
        instru_id = request.POST.get('rid')
        update_stat = request.POST.get('update_stat')
        remarks = request.POST.get('remarks')
        InstrumentType.objects.filter(id=instru_id).update(status=update_stat,remarks=remarks)### Update the status in InstrumentType table

        messages.add_message(request, messages.SUCCESS, 'Successfully updated the status in Instruments table.') #showing a success message
        return redirect('instrumentsMaster_list')

    InstrumentMaster_list = InstrumentType.objects.all().order_by('Equipment_Name')
    imaging_types_master_list = imaging_types.objects.all().values()
    imaging_types_arr = {}

    for img_type in imaging_types_master_list:
        img_id = img_type['Imaging_Type_ID']
        img_nm = img_type['Imaging_Type']
        imaging_types_arr[img_id] = img_nm

    #print(imaging_types_arr)


    context = {'InstrumentMaster_list': InstrumentMaster_list, 'imaging_types_arr': imaging_types_arr}
    return render (request, 'file_upload1/instruments_master_view.html', context)
    
def search_view(request):
    query_name = request.GET.get('organism_name[]')
    print("query_name")
    ontologies = client.suggest(query_name, ontology=None)
    terms = ontologies.items()
    
    return render(request, 'file_upload1/autosuggest_list_options.html', {"terms":terms})

def load_provider(request):
    userid=str(request.user.pk)
    print(userid)
    query_name = request.GET.get('project')
    Study_value=request.GET.get('study_id')
    sample_type_id=request.GET.get('sample_type_id')
    samplemaster_id=request.GET.get('samplemaster_id')
    print(query_name)
    print(Study_value)
    print(sample_type_id)
    if Study_value:
        print(Study_value)
        results = samples_common_fields.objects.filter(Study_ID=Study_value).order_by('Sample_Type_ID')
        print(results)
        
        results1 = samples_master.objects.filter(Imaging_Type_ID=samplemaster_id,db_status='D').order_by('Field_Name')
        print(results1)
        data = {
            'results': list(results.values()),  # Convert QuerySet to list of dictionaries
            'results1': list(results1.values())  # Convert QuerySet to list of dictionaries
        }

        # Return the combined data in JSON format
        return JsonResponse(data)

    if sample_type_id:
        sample_type_id = request.GET.get('sample_type_id')
        results = samples_common_fields.objects.filter(Sample_Type_ID=sample_type_id)     
        return render(request,'file_upload1/Sample_Type_ID_Single_value.html',{'results': results})
 
    if query_name:
        ontologies = client.suggest(query_name, ontology=None)
        terms = ontologies.items()
        autosuggest_string = ''
        for key, value in terms:
        # Check if the key is 'response'
            if key == 'response':
                # Get the 'docs' list from the value
                docs = value['docs']
                # Iterate over the documents in 'docs'
                for doc in docs:
                    # Extract the autosuggest value from each document
                    autosuggest_value = doc['autosuggest']
                    autosuggest_string += autosuggest_value + '\n'
    

        return render(request, 'file_upload1/autosuggest_list_options.html', {"terms":autosuggest_string})
    
@login_required
@csrf_exempt
def MasterListView(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
    context={}    
    userid=str(request.user.pk)
    print(userid)
    ExperimantMaster_list=experiments_master.objects.all().order_by('Field_Name')
    # gen_excel_files_arr  = sample_excel_file_upload_download.objects.values('study_id', 'sample_excel_file_nm', 'file_status').filter(user_id=userid)

    context = {'ExperimantMaster_list': ExperimantMaster_list}
    return render (request, 'file_upload1/experiment_list_view.html', context)

def load_providerstudy(request):
    study_name = request.GET.get('study')
    instrument_name = request.GET.get('instrument')
    instrumenttype_name = request.GET.get('instrument_type')
    manufacturer_name = request.GET.get('manufacturer')
    study_value = request.GET.get('studyID')
    exp_type_value = request.GET.get('Exp_type_id')
    expmaster_id=request.GET.get('expmaster_id')
    # print(instrument_name)
    # print(instrumenttype_name)
    if study_value:
        print(study_value)
        results = experiments_common_fields.objects.filter(Study_ID=study_value,db_status='D').order_by('Experiment_Type_ID')
        print(results)
        
        results1 = experiments_master.objects.filter(Imaging_Type_ID=expmaster_id,db_status='D').order_by('Field_Name')
        print(results1)
        data = {
            'results': list(results.values()),  # Convert QuerySet to list of dictionaries
            'results1': list(results1.values())  # Convert QuerySet to list of dictionaries
        }

        # Return the combined data in JSON format
        return JsonResponse(data)

    if exp_type_value:
        print(exp_type_value)
        results = experiments_common_fields.objects.filter(Experiment_Type_ID=exp_type_value,db_status='D')
        return render(request,'file_upload1/Experiment_Type_ID_Single_value.html',{'results': results})
    if study_name:
        split_values = study_name.split('#')

        # Retrieve the last '#' value
        last_value = split_values[-1]

        # print(last_value)
        results = InstrumentType.objects.filter(Imaging_Type_ID=last_value,db_status='D').order_by('Equipment_Name').values('Equipment_Name').distinct()

        # print(results)
        return render(request, 'file_upload1/instrument_dropdown_list_options.html', {"results": results})
    
    elif manufacturer_name and instrumenttype_name and instrument_name:
        results = InstrumentType.objects.filter(
            Manufacturer=manufacturer_name,
            db_status='D',
            Equipment_Type=instrumenttype_name,
            Equipment_Name=instrument_name
        ).order_by('Model').values('Model').distinct()

        # print("Query:", results.query)  # Print the generated SQL query
        return render(request, 'file_upload1/model_dropdown_list_options.html', {"results": results})

    elif instrumenttype_name and instrument_name:
        results = InstrumentType.objects.filter(
            Equipment_Type=instrumenttype_name,
            db_status='D',
            Equipment_Name=instrument_name
        ).order_by('Manufacturer').values('Manufacturer').distinct()

        # print("Query:", results.query)  # Print the generated SQL query
        return render(request, 'file_upload1/manufacturer_dropdown_list_options.html', {"results": results})

    # Check if only instrument_name is present
    elif instrument_name:
        results = InstrumentType.objects.filter(
            Equipment_Name=instrument_name,
            db_status='D'
        ).order_by('Equipment_Type').values('Equipment_Type').distinct()

        # print("Query:", results.query)  # Print the generated SQL query
        return render(request, 'file_upload1/instrumenttype_dropdown_list_options.html', {"results": results})


#     if instrument_name:
#         # print(instrument_name)
#         results = InstrumentType.objects.filter(Equipment_Name=instrument_name,db_status='D').order_by('Equipment_Type').values('Equipment_Type').distinct()

#         # print(results)
#         return render(request, 'file_upload1/instrumenttype_dropdown_list_options.html', {"results": results})


#     if instrumenttype_name and instrument_name:
#         print("instrumenttype_name",instrumenttype_name)
#         print("instrument_name",instrument_name)
#         results = InstrumentType.objects.filter(Equipment_Type=instrumenttype_name,db_status='D',Equipment_Name=instrument_name).order_by('Manufacturer').values('Manufacturer').distinct()
        
#         print("query",results.query)
#         # results = InstrumentType.objects.filter(Equipment_Type=instrumenttype_name,db_status='D', Equipment_Name=instrument_name).order_by('Manufacturer').values('Manufacturer').distinct()

#         # print(results)
#         return render(request, 'file_upload1/manufacturer_dropdown_list_options.html', {"results": results})

#     if manufacturer_name:
#         # print(manufacturer_name)
#         # print("instrumenttype_name",instrumenttype_name)
#         # print("instrument_name",instrument_name)
#         results = InstrumentType.objects.filter(
#             Manufacturer=manufacturer_name,
#     Equipment_Type=instrumenttype_name,
#     db_status='D',
#     Equipment_Name=instrument_name
# ).order_by('Model').values('Model').distinct()
#         # results = InstrumentType.objects.filter(Manufacturer=manufacturer_name,db_status='D').order_by('Model').values('Model').distinct()

#         # print(results)
#         return render(request, 'file_upload1/model_dropdown_list_options.html', {"results": results})

@login_required
@csrf_exempt
def UserMasterListView(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
    context={}
    userid=str(request.user.pk)
    print(userid)
    UserMasterRequest_list=AdminMasterTable.objects.all().order_by('Name')
    # gen_excel_files_arr  = sample_excel_file_upload_download.objects.values('study_id', 'sample_excel_file_nm', 'file_status').filter(user_id=userid)

    if request.method == 'POST':
        rec_id = request.POST['rid']
        info_lvl = 'info_lvl_'+rec_id
        info_lvl_f = request.POST[info_lvl]
        man_stat = 'man_stat_'+rec_id
        man_stat_f = request.POST[man_stat]
        html_ele = 'html_ele_'+rec_id
        html_ele_f = request.POST[html_ele]
        remarks = 'remarks_'+rec_id
        remarks_f = request.POST[remarks]
        update_stat = request.POST['update_stat']
        img_typ_id = request.POST['img_typ_id']
        fnm = request.POST['fnm']
        cur_stat = request.POST['cur_stat']
        ibia_section = request.POST['ibia_section']
        
        if ibia_section == 'Sample':### Update samples_master table
            print('Sample')
            if cur_stat == 'Pending' and update_stat == 'Approved':
                samples_master.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=img_typ_id),Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=html_ele_f),Field_Name=fnm,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,remarks=remarks_f)
                AdminMasterTable.objects.filter(id=rec_id).update(Form_Element_ID=html_ele_f,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,status='Approved',remarks=remarks_f)### Update the AdminMasterTable Status in AdminMasterTable table
            elif cur_stat == 'Pending' and update_stat == 'Rejected':
                AdminMasterTable.objects.filter(id=rec_id).update(Form_Element_ID=html_ele_f,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,status='Rejected',remarks=remarks_f)### Update the AdminMasterTable Status in AdminMasterTable table
            else:
                if update_stat == 'Approved':
                    samples_master.objects.filter(Imaging_Type_ID=img_typ_id,Field_Name=fnm).update(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=img_typ_id),Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=html_ele_f),Field_Name=fnm,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,db_status='D',remarks=remarks_f)
                elif update_stat == 'Rejected':
                    samples_master.objects.filter(Imaging_Type_ID=img_typ_id,Field_Name=fnm).update(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=img_typ_id),Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=html_ele_f),Field_Name=fnm,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,db_status='ND',remarks=remarks_f)

                AdminMasterTable.objects.filter(id=rec_id).update(Form_Element_ID=html_ele_f,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,status=update_stat,remarks=remarks_f)### Update the AdminMasterTable Status in AdminMasterTable table
        elif ibia_section == 'Experiment':### Update experiments_master table
            print('Experiment')
            if cur_stat == 'Pending' and update_stat == 'Approved':
                experiments_master.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=img_typ_id),Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=html_ele_f),Field_Name=fnm,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,remarks=remarks_f)
                AdminMasterTable.objects.filter(id=rec_id).update(Form_Element_ID=html_ele_f,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,status='Approved',remarks=remarks_f)### Update the AdminMasterTable Status in AdminMasterTable table
            elif cur_stat == 'Pending' and update_stat == 'Rejected':
                AdminMasterTable.objects.filter(id=rec_id).update(Form_Element_ID=html_ele_f,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,status='Rejected',remarks=remarks_f)### Update the AdminMasterTable Status in AdminMasterTable table
            else:
                if update_stat == 'Approved':
                    experiments_master.objects.filter(Imaging_Type_ID=img_typ_id,Field_Name=fnm).update(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=img_typ_id),Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=html_ele_f),Field_Name=fnm,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,db_status='D',remarks=remarks_f)
                elif update_stat == 'Rejected':
                    experiments_master.objects.filter(Imaging_Type_ID=img_typ_id,Field_Name=fnm).update(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=img_typ_id),Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=html_ele_f),Field_Name=fnm,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,db_status='ND',remarks=remarks_f)

                AdminMasterTable.objects.filter(id=rec_id).update(Form_Element_ID=html_ele_f,Information_Level=info_lvl_f,Mandatory_Status=man_stat_f,status=update_stat,remarks=remarks_f)### Update the AdminMasterTable Status in AdminMasterTable table
        
        messages.add_message(request, messages.SUCCESS, 'Successfully updated the record in the IBIA database.') #showing a success message
        return redirect('userMaster_list')
    
    context = {'UserMasterRequest_list': UserMasterRequest_list}
    return render (request, 'file_upload1/userMasterRequest_list_view.html', context)

@login_required
@csrf_exempt
def createInstrumentTypeTable(request):
    print(dict(request.POST))
    userid=str(request.user.pk)
    print(userid)
    if request.method == 'POST':
        form = InstrumentTypeForm(request.POST)
        if form.is_valid():
           
            imagetype = request.POST['Imaging_Type_ID']
            Equipment_Name = request.POST['Equipment_Name']
            Equipment_Type = request.POST['Equipment_Type']
            Manufacturer = request.POST['Manufacturer']
            Model = request.POST['Model']

            form_processed=form.save(commit=False)
            
            form_processed.Imaging_Type_ID_id=imagetype
            form_processed.Equipment_Name=Equipment_Name
            form_processed.Equipment_Type=Equipment_Type
            form_processed.Manufacturer=Manufacturer
            form_processed.Model=Model
            form_processed.status='Pending'
            form_processed.user_id=userid
            
            form_processed.save()
        
      
        smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.ehlo()
        smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
        #    print("email") 
        username = SimpleLazyObject(request.user)
        email_from = 'ibiasupport@ibdc.rcb.res.in'
        email_to=['ibiasupport@ibdc.rcb.res.in','mayuri.jain@ibdc.rcb.res.in']
        email_cc=request.user.email
        message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+", ".join(email_to)+""">
Cc: CC Person <"""+email_cc+""">
MIME-Version: 1.0
Content-type: text/html
Subject: Instrument Type Entry from user:"""+email_cc+"""

Dear Admin,
<br/>
<p>This is an automatically generated email.</p>

<p>Image Type is: """+imagetype+"""</p>
<p>Please Process the request</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""


        print(message)
        smtpserver.sendmail(email_from, email_to + [email_cc], message)
        smtpserver.close()
        print("mail send")
        messages.add_message(request, messages.SUCCESS, 'Successfully Send Email to Admin') #showing a success message

        return redirect('dashboard')
    else:
        form = InstrumentTypeForm()

    return render(request,'file_upload1/InstrumentTypeInsert.html',{'form': form})


def images_directory_download(request, study_id):

    sid = study_id

    images_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status','user_id').filter(Study_ID=study_id)
    userid = images_arr[0]['user_id']

    print(images_arr.query)
    if images_arr.exists():
        pid_final = images_arr[0]['Project_ID']
        #pid_final = "IBIAP_1000000034"
        ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
        print(ftp_username_qs[0]['ftp_username'])
        ftp_user = ftp_username_qs[0]['ftp_username']
        # context['img_dir_nm'] = img_dir_nm = os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
        print('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
        img_dir_nm = os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
        print(img_dir_nm[0])
        #folder_path='/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'+img_dir_nm[0]+'/'
        folder_path='/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'
        # folder_name = os.path.basename(folder_path)
        #folder_name=img_dir_nm[0]
        folder_name=sid
        print(folder_name)
        zip_file_path = os.path.join(settings.MEDIA_ROOT, f'{folder_name}.zip')

        # Create a zip file
        with zipfile.ZipFile(zip_file_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, folder_path)
                    zipf.write(file_path, rel_path)

        # Serve the zip file as a response
        with open(zip_file_path, 'rb') as zip_file:
            response = HttpResponse(zip_file.read(), content_type='application/zip')
            response['Content-Disposition'] = f'attachment; filename="{folder_name}.zip"'

        # Delete the temporary zip file
        os.remove(zip_file_path)

        return response

'''
def images_directory_download(request, study_id):
    # root_dir = os.path.join(settings.MEDIA_ROOT, 'histopathology_images', 'test1')
    # folder_tree = list_folders(root_dir)
    # print(folder_tree)
    userid=str(request.user.pk)
    print(userid)
    #sid = 'PPS_1000000074'
    sid = study_id
    images_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status').filter(user_id=userid,Study_ID=study_id)
    print(images_arr.query)
    if images_arr.exists():
        pid_final = images_arr[0]['Project_ID']
        #pid_final = "IBIAP_1000000034"
        ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
        print(ftp_username_qs[0]['ftp_username'])
        ftp_user = ftp_username_qs[0]['ftp_username']
        # context['img_dir_nm'] = img_dir_nm = os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
        print('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
        img_dir_nm = os.listdir('/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/')
        print(img_dir_nm[0])
        #folder_path='/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'+img_dir_nm[0]+'/'
        folder_path='/IBIA/'+ftp_user+'/IBIA/'+pid_final+'/'+sid+'/'
        # folder_name = os.path.basename(folder_path)
        #folder_name=img_dir_nm[0]
        folder_name=sid
        print(folder_name)
        zip_file_path = os.path.join(settings.MEDIA_ROOT, f'{folder_name}.zip')

        # Create a zip file
        with zipfile.ZipFile(zip_file_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, folder_path)
                    zipf.write(file_path, rel_path)

        # Serve the zip file as a response
        with open(zip_file_path, 'rb') as zip_file:
            response = HttpResponse(zip_file.read(), content_type='application/zip')
            response['Content-Disposition'] = f'attachment; filename="{folder_name}.zip"'

        # Delete the temporary zip file
        os.remove(zip_file_path)

        return response

'''
    
# @login_required
# @csrf_exempt
# def SuperUserMasterListView(request):### Showing the list of Generated / Uploaded Excel Template Files to Download by Submitter
#     context={}    
#     userid=str(request.user.pk)
#     print(userid)
#     sample_form=samples_masterForm()
#     experiment_form=experiments_masterForm()
#     element_type=ibia_form_element_types.objects.all()
#     UserMasterRequest_list=AdminMasterTable.objects.all().order_by('Name')
#     print("hi")
#     context = {'UserMasterRequest_list': Useform_processed.user_id = userid rMasterRequest_list,'element_type':element_type}
#     # gen_excel_files_arr  = sample_excel_file_upload_download.objects.values('study_id', 'sample_excel_file_nm', 'file_status').filter(user_id=userid)
#     if request.method=='POST':
#         status = ''
#         information_level = ''
#         typevalue = ''
#         requestName = ''
#         imagetypeID = ''
#         mandatory_status = ''
#         element_type = ''
#         for key, value in request.POST.items():
#             if key.startswith('status_'):
#                 # Retrieve status value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 status = value
#                 # Now 'status' contains the status value for the row_number

#             elif key.startswith('information_level_'):
#                 # Retrieve information_level value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 information_level = value
#                 # Now 'information_level' contains the information_level value for the row_number
#             elif key.startswith('type_'):
#                 # Retrieve information_level value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 typevalue = value
#                 # Now 'information_level' contains the information_level value for the row_number
#             elif key.startswith('name_'):
#                 # Retrieve information_level value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 requestName = value
#                 # Now 'information_level' contains the information_level value for the row_number
#             elif key.startswith('imaging_type_id_'):
#                 # Retrieve information_level value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 imagetypeID = value
#                 # Now 'information_level' contains the information_level value for the row_number
#             elif key.startswith('mandatory_status_'):
#                 # Retrieve information_level value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 mandatory_status = value
#                 # Now 'information_level' contains the information_level value for the row_number
#             elif key.startswith('element_type_'):
#                 # Retrieve information_level value for a particular row
#                 row_number = key.split('_')[-1]  # Extract row number from the key
#                 element_type = value
#                 # Now 'information_level' contains the information_level value for the row_number
#             else:
#                 print("please check")

#         print("values :",typevalue )
#         print("imagetypeID :",imagetypeID )
#         if typevalue=='Sample':
#             print(typevalue)

#             if  sample_form.is_valid():
            
#                 samples_master.objects.create(Field_Name=requestName,Information_Level=information_level,Mandatory_Status=mandatory_status,
#                 Form_Element_ID_id=element_type,Imaging_Type_ID_id=imagetypeID)

#                 messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the details.') #showing a success message
#                 return redirect('file_upload1/superuserMasterRequest_list_view.html', context) #url of the Step2 generate CSV template 
#             else:
#                 print("please check")
#         else:
#             print(typevalue)
#             if  experiment_form.is_valid():
#                 print(experiment_form.errors)
#                 exp_form_instance=experiment_form.save(commit=False)
#                 exp_form_instance.Field_Name=requestName
#                 exp_form_instance.Information_Level=information_level
#                 exp_form_instance.Mandatory_Status=mandatory_status
#                 exp_form_instance.Form_Element_ID_id=element_type
#                 exp_form_instance.Imaging_Type_ID_id=imagetypeID
#                 exp_form_instance.save()
                
#                 messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the details.') #showing a success message
#                 return redirect('file_upload1/superuserMasterRequest_list_view.html', context) #url of the Step2 generate CSV template 

           

#     return render (request, 'file_upload1/superuserMasterRequest_list_view.html', context)

# @login_required
# @csrf_exempt
# def SuperUserMasterListView(request):
#     context={}    
#     userid=str(request.user.pk)
#     print(userid)
#     sample_form=samples_masterForm()
#     experiment_form=experiments_masterForm()
#     element_type=ibia_form_element_types.objects.all()
#     UserMasterRequest_list=AdminMasterTable.objects.all().order_by('Name')
#     print("hi")
#     context = {'UserMasterRequest_list': UserMasterRequest_list,'element_type':element_type}
   
#     if request.method == 'POST' and request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest':
#         id = request.POST.get('row_id')
#         typevalue = request.POST.get('type')
#         imagetypeID = request.POST.get('imaging_type_id')
#         requestName = request.POST.get('name')
#         status = request.POST.get('status')
#         information_level = request.POST.get('information_level')
#         mandatory_status = request.POST.get('mandatory_status')
#         element_type = request.POST.get('element_type')

#         # Update the row in the database
#         try:
#             row = AdminMasterTable.objects.get(pk=id)
#             row.name = name
#             row.status = status
#             # row.information_level = information_level
#             # row.mandatory_status = mandatory_status
#             # row.element_type = element_type
#             row.save()
#             # return JsonResponse({'success': True})
#             return redirect('file_upload1/superuserMasterRequest_list_view.html', context)
#         except AdminMasterTable.DoesNotExist:
#             # return JsonResponse({'success': False, 'error': 'Row does not exist'})
#             return redirect('file_upload1/superuserMasterRequest_list_view.html', context)
#     else:
#         element_type=ibia_form_element_types.objects.all()
#         UserMasterRequest_list=AdminMasterTable.objects.all().order_by('Name')
#         print("hi")
#         context = {'UserMasterRequest_list': UserMasterRequest_list,'element_type':element_type}
#         # return JsonResponse({'success': False, 'error': 'Invalid request'})
#         # return JsonResponse({'success': context})
#         # return redirect('superuserMaster_list', context)
#         return redirect('file_upload1/superuserMasterRequest_list_view.html',context)

@login_required
def study_update(request, pk):
    context = {}
    print("pk",pk)
    obj = get_object_or_404(Study, pk=pk)
    form = UserStudyEdit(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Your Study information has been updated successfully.')
        return redirect('study_display')

    context["form"] = form
    return render(request, "file_upload1/study_form.html", context)

@login_required
def project_update(request, pk):
    context = {}
    print("pk",pk)
    obj = get_object_or_404(Project, pk=pk)
    form = UserProjectEdit(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Your Project information has been updated successfully.')
        return redirect('project_display')

    context["form"] = form
    return render(request, "file_upload1/project_form.html", context)

@login_required
@csrf_exempt
def super_user(request):
    context = {}
    userid = str(request.user.pk)
    print(userid)

    if not request.user.is_superuser:
        return redirect('dashboard')
    elif  request.user.profile.group_id == 2:
        return redirect('review_decision')
    elif  request.user.profile.group_id == 3:
        return redirect('sampleMaster_list')

    users_data_arr = Profile.objects.select_related('organization').all().exclude(user__is_superuser=True)
    #print(users_data_arr)

    if request.method == 'POST':
        print('Entering for form data processing..')
        user_id = request.POST.get('id')
        email_id = request.POST.get('email_id')
        role_val = request.POST.get('role')
        user_name = request.POST.get('user')

        Profile.objects.filter(user_id=user_id).update(group_id=role_val)
        print(role_val)
        print(email_id)

        if role_val == '2':# IBIA Review Committee Member Role Assignment
            print('Entering for email..')
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
            # print("email")
            username = SimpleLazyObject(request.user)
            #email_to=request.user.email
            email_to = str(email_id)
            email_from = 'ibiasupport@ibdc.rcb.res.in'
            email_from = str(email_from)
            print(email_to)
            print(type("From: IBDC Support <"))
            print(type(email_from))
            print(type(""">"""))
            #additional_recipients = ['mayuri.jain@ibdc.rcb.res.in', 'arun.sharma@ibdc.rcb.res.in']  # Add your additional recipients here
            additional_recipients = ['ibiasupport@ibdc.rcb.res.in']  # Add your additional recipients here
            # Combine the primary recipient and additional recipients
            all_recipients = [email_to] + additional_recipients
            message = MIMEMultipart()
            message['From'] = 'IBDC Support <ibiasupport@ibdc.rcb.res.in>'
            message['To'] = ', '.join(all_recipients)  # Add additional recipients
            message['Subject'] = f"""Regarding IBIA Review Committee Member Role Assignment"""

            body = f"""<br/>
            <b>Dear {user_name},</b>
            <br/>
            <p>This is an automatically generated email.</p>
            <p><b>Congratulations! We are pleased to inform that you have been assigned a Review Committee Member role for IBIA.</b></p>

            <p>Wish you all the best for the new work assignments.</p>

            <p>For more details regarding your tasks, please follow the link: https://ibdc.dbt.gov.in/ibia/file_upload1/review_decision</p>

            <p>For any further assistance kindly contact us at: ibiasupport@ibdc.rcb.res.in</p>
            <p>Regards</p>
            <p>Team IBIA</p>
            <p>Indian Biological Data Centre </p>
            """

            message.attach(MIMEText(body, 'html'))

            print(message)
            smtpserver.sendmail('ibiasupport@ibdc.rcb.res.in', all_recipients, message.as_string())
            smtpserver.close()

            print("Mail sent")

            # You can update the studies based on the form data
            context = {'users_data_arr': users_data_arr}
            return redirect('super_user')

        elif role_val == '3':## Data Curator Role Assignment
            print('Entering for email..')
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
            # print("email")
            username = SimpleLazyObject(request.user)
            #email_to=request.user.email
            email_to = str(email_id)
            email_from = 'ibiasupport@ibdc.rcb.res.in'
            email_from = str(email_from)
            print(email_to)
            print(type("From: IBDC Support <"))
            print(type(email_from))
            print(type(""">"""))
            #additional_recipients = ['mayuri.jain@ibdc.rcb.res.in', 'arun.sharma@ibdc.rcb.res.in']  # Add your additional recipients here
            additional_recipients = ['ibiasupport@ibdc.rcb.res.in']  # Add your additional recipients here
            # Combine the primary recipient and additional recipients
            all_recipients = [email_to] + additional_recipients
            message = MIMEMultipart()
            message['From'] = 'IBDC Support <ibiasupport@ibdc.rcb.res.in>'
            message['To'] = ', '.join(all_recipients)  # Add additional recipients
            message['Subject'] = f"""Regarding IBIA Data Curator Role Assignment"""

            body = f"""<br/>
            <b>Dear {user_name},</b>
            <br/>
            <p>This is an automatically generated email.</p>
            <p><b>Congratulations! You have been assigned a Data Curator role for IBIA.</b></p>

            <p>Wish you all the best for the new work assignments.</p>

            <p>For more details regarding your tasks, please follow the link: https://ibdc.dbt.gov.in/ibia/file_upload1/data_curator</p>

            <p>For any further assistance kindly contact us at: ibiasupport@ibdc.rcb.res.in</p>
            <p>Regards</p>
            <p>Team IBIA</p>
            <p>Indian Biological Data Centre </p>
            """

            message.attach(MIMEText(body, 'html'))

            print(message)
            smtpserver.sendmail('ibiasupport@ibdc.rcb.res.in', all_recipients, message.as_string())
            smtpserver.close()

            print("Mail sent")

        # You can update the studies based on the form data
        context = {'users_data_arr': users_data_arr}
        return redirect('super_user')

    context = {'users_data_arr': users_data_arr}
    return render(request, 'file_upload1/super_user.html', context)

@login_required
@csrf_exempt
def review_decision(request):
    context = {}
    userid = str(request.user.pk)
    print(userid)

    if request.user.profile.group_id == 1:
        return redirect('dashboard')
    elif request.user.profile.group_id == 2:
        return redirect('sampleMaster_list')
    elif request.user.is_superuser:
        return redirect('super_user')

    s_form = StudyForm()
    imaging_types_arr_final = dict()
    study_data_browse_arr = Study.objects.all().values('id','created','modified','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date','reviewer_status','remarks','user_id','licence_type','no_images','images_dir_size').filter(db_status='D',submitter_status='S').order_by('reviewer_status')
    
    ###########################################################
    ########## To update archived directory size ##############
    ###########################################################

    study_data_size_arr = Study.objects.all().values('id','created','modified','study_id', 'no_images','images_dir_size').filter(reviewer_status='A',db_status='D',submitter_status='S',licence_type='OA',images_dir_size='').order_by('reviewer_status')

    if study_data_size_arr:
        result_dict = {}
        try:
            result = subprocess.run(["/home/ibdc/ibia/dir_size_cp.sh"], capture_output=True, text=True, check=True)
            size = result.stdout.strip().split('\n')
            for line in size:
                #print(f"Linechk: {line}")  # Print each line separately to terminal
                size_only_arr = line.split('#')
                if len(size_only_arr) == 2:
                    #print(size_only_arr[0])
                    #print(size_only_arr[1])
                    kiy=size_only_arr[0]
                    vll=size_only_arr[1]
                    result_dict[kiy] = vll
                    #return HttpResponse(f"Size: {size}")
                    #return JsonResponse({"status": "success", "size": size})
        except subprocess.CalledProcessError as e:
            return JsonResponse({
                "status": "error",
                "error": e.stderr or str(e)
            })

        #print(result_dict)
        for slrow in study_data_size_arr:
            std_id_k = slrow['study_id']
            img_dir_size = result_dict.get(std_id_k, 'N/A')## returns 0 if key is missing
            std_id_obz1 = get_object_or_404(Study, study_id=std_id_k)
            std_id_obz1.images_dir_size = img_dir_size
            std_id_obz1.save()


        ########################################################
        ######### To update Study-wise number of images ########
        ########################################################

    study_data_no_images_arr = Study.objects.all().values('id','created','modified','study_id', 'no_images','images_dir_size').filter(reviewer_status='A',db_status='D',submitter_status='S',no_images='').order_by('reviewer_status')

    if study_data_no_images_arr:

        img_numb_arr = experiments_distinct_fields.objects.filter(image_validation_status='Ok', db_status='D').values('Study_ID').annotate(sample_count=Count('Sample_Identifier'))

        #print(img_numb_arr)
        # Convert to dictionary: { Study_ID: sample_count }

        img_numb_dict = {item['Study_ID']: item['sample_count'] for item in img_numb_arr}
        #print(img_numb_dict)
        #print()

        for img_no_study in study_data_no_images_arr:
            #print(img_no_study['study_id'])
            std_id_k = img_no_study['study_id']
            #print(img_no_study['no_images'])
            #print(img_numb_dict[std_id_k])
            img_num_up = img_numb_dict[std_id_k]
            std_id_obz = get_object_or_404(Study, study_id=std_id_k)
            std_id_obz.no_images = img_num_up
            std_id_obz.save()

    if request.method == 'POST':
        study_id = request.POST.get('studyid')
        study_id_dsp = request.POST.get('study_id')
        review_status = request.POST.get('review_status')
        remark = request.POST.get('remarks')

        study_data_browse_arr2 = Study.objects.all().values('id','created','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date','reviewer_status','remarks','user_id','licence_type').filter(db_status='D',study_id=study_id_dsp).order_by('reviewer_status')

        usid = study_data_browse_arr2.values()[0]['user_id']
        usrr_arr = Profile.objects.all().values('user_id','email').filter(user_id=usid)
        email_to = usrr_arr.values()[0]['email']
        #print(email_to)

        if review_status == 'A' or review_status == 'D':
            decision = ''
            decision_msg = ''
            if review_status == 'A':
                decision = 'Approved'
                decision_msg = '<b>Congratulations! your study has been approved by the IBIA review committee.</b>'
            elif review_status == 'D':
                decision = 'Rejected'
                decision_msg = '<b>Unfortunately, your study has been rejected by the IBIA review committee.</b> However, you are always welcome to submit new and more studies on IBIA to ehance and promote the research data sharing for better science. We wish you all the best for your future submissions.'
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
            # print("email")
            username = SimpleLazyObject(request.user)
            #email_to = request.user.email
            #email_to = 'ibiasupport@ibdc.rcb.res.in'
            email_from = 'ibiasupport@ibdc.rcb.res.in'
            email_from = str(email_from)
            print(email_to)
            print(type("From: IBDC Support <"))
            print(type(email_from))
            print(type(""">"""))
            additional_recipients = ['mayuri.jain@ibdc.rcb.res.in', 'ibiasupport@ibdc.rcb.res.in']  # Add your additional recipients here
            # Combine the primary recipient and additional recipients
            all_recipients = [email_to] + additional_recipients
            message = MIMEMultipart()
            message['From'] = 'IBDC Support <ibiasupport@ibdc.rcb.res.in>'
            message['To'] = ', '.join(all_recipients)  # Add additional recipients
            message['Subject'] = f"""IBIA Review Decision for Study submitted on IBIA having Accession: {study_id_dsp}"""

            body = f"""<br/>
            Dear Submitter,
            <br/>
            <p>This is an automatically generated email.</p>
            <p>The decision has been made on the study submitted by you having <b>IBIA Study Accession: {study_id_dsp}</b></p>

            <p>{decision_msg}</p>

            <p>For more details, please follow the link: https://ibdc.dbt.gov.in/ibia/studybrowse/</p>

            <p>For any further assistance kindly contact us at: ibiasupport@ibdc.rcb.res.in</p>
            <p>Regards</p>
            <p>Team IBIA</p>
            <p>Indian Biological Data Centre </p>
            """

            message.attach(MIMEText(body, 'html'))

            print(message)
            if study_id_dsp != 'None':
                smtpserver.sendmail('ibiasupport@ibdc.rcb.res.in', all_recipients, message.as_string())
                smtpserver.close()

            print("Mail sent")

        print(review_status, study_id, remark)

        # Update the specific study
        Study.objects.filter(id=study_id).update(reviewer_status=review_status, remarks=remark)

        # Process your form data here
        # You can update the studies based on the form data
        context = {'study_data_browse': study_data_browse_arr}
        return redirect('review_decision')

        # Update the user FTP permissions according to review committee decision
        #user_id_arr = Study.objects.all().values('id','created','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date','reviewer_status','remarks','user_id').filter(db_status='D',id=study_id).order_by('reviewer_status')
        #print(user_id_arr)
        #usid = user_id_arr.values()[0]['user_id']
        #Profile.objects.filter(user_id=usid).update(reviewer_status=review_status)

    context = {'study_data_browse': study_data_browse_arr}
    return render(request, 'file_upload1/review_decision.html', context)

@login_required
@csrf_exempt
def review_status_user(request):
    context = {}
    userid = str(request.user.pk)
    print(userid)
    s_form = StudyForm()
    imaging_types_arr_final = dict()
    study_data_browse_arr = Study.objects.all().values('id','created','modified','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date','submitter_status','reviewer_status','remarks').filter(user_id=userid).order_by('reviewer_status')

    context = {'study_data_browse': study_data_browse_arr}
    return render(request, 'file_upload1/review_status_user.html', context)

@login_required
@csrf_exempt
def download_excel_sam_exp(request):
    file_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'IBIA_samples_experiment_metadata_bulk.xlsx')
    with open(file_path, 'rb') as f:
        response = HttpResponse(f.read(), content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="IBIA_samples_experiment_metadata_bulk.xlsx"'
        return response

@login_required
@csrf_exempt
def download_instrument_bulk(request):
    file_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'IBIA_instruments_metadata_bulk.xlsx')
    with open(file_path, 'rb') as f:
        response = HttpResponse(f.read(), content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="IBIA_instruments_metadata_bulk.xlsx"'
        return response

@login_required
@csrf_exempt
def createAdminMasterTableBulk(request):
    print(dict(request.POST))
    context = {}
    userid = str(request.user.pk)
    print(userid)

    imaging_types_master_list = imaging_types.objects.all().values()
    imaging_types_arr = {}

    for img_type in imaging_types_master_list:
        img_id = img_type['Imaging_Type_ID']
        img_nm = img_type['Imaging_Type']
        imaging_types_arr[img_id] = img_nm

    print(imaging_types_arr)

    
    if request.method == 'POST':
        form = AdminMasterTableBulkForm(request.POST, request.FILES)
        
        if form.is_valid():
            excel_file = request.FILES['excel_file']
            wb = load_workbook(excel_file)
            sheet = wb.active

            # Get the maximum number of columns from the first row
            max_columns = len([cell for cell in sheet[1] if cell.value is not None])

            # Validate data
            errors = []
            for row_idx, row in enumerate(sheet.iter_rows(min_row=2, max_col=max_columns, values_only=False), start=2):
                # Check if the entire row is empty
                if all(cell.value is None or cell.value == '' for cell in row):
                    break

                for col_idx, cell in enumerate(row, start=1):
                    if col_idx <= max_columns and (cell.value is None or cell.value == ''):
                        errors.append(f"Row {row_idx}, Column {col_idx} is empty.")

            if errors:
                for error in errors:
                    messages.error(request, error)
                return redirect('master_value_bulk')

            #excel_file = request.FILES['excel_file']
            filename = excel_file.name

            # Create the base filename
            base_filename = f'{userid}_Files.xlsx'

            # Construct the full path to the file
            file_dir = os.path.join(settings.MEDIA_ROOT, 'Master_Sample_Exp')
            os.makedirs(file_dir, exist_ok=True)  # Ensure the directory exists
            
            base_filepath = os.path.join(file_dir, base_filename)

            # Check if the file already exists
            if os.path.exists(base_filepath):
                # Get the count of existing files with the same base filename
                count = 1
                while os.path.exists(os.path.join(file_dir, f'{userid}_Files_{count}.xlsx')):
                    count += 1

                # Append the count to the filename
                new_filename = f'{userid}_Files_{count}.xlsx'
            else:
                # If the file doesn't exist, use the base filename
                new_filename = base_filename
            
            # Save the uploaded file with the new name
            new_filepath = os.path.join(file_dir, new_filename)
            with open(new_filepath, 'wb') as destination:
                for chunk in excel_file.chunks():
                    destination.write(chunk)
            
            df = pd.read_excel(new_filepath)

            # Check for blank values in the DataFrame
            if df.isnull().values.any():
                messages.error(request, 'Error: Blank values are not allowed.')
                return redirect('master_value_bulk')

            # Iterate over each row in the DataFrame and create instances in the database
            instances = []
            for index, row in df.iterrows():
                instance = AdminMasterTable(
                    user=request.user,
                    Type=row['Type (Sample/Experiment)'],
                    Imaging_Type_ID_id=row['Imaging Type ID'],
                    Name=row['Metadata Field Name'],
                    status='Pending',
                    excel_file=f'Master_Sample_Exp/{new_filename}',
                    excel_filename=new_filename,
                )
                instances.append(instance)

            AdminMasterTable.objects.bulk_create(instances)
          
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
            #    print("email") 
            username = SimpleLazyObject(request.user)
            email_to=['ibiasupport@ibdc.rcb.res.in']
            email_cc=request.user.email
            message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
    To: To Person <"""+", ".join(email_to)+""">
    Cc: CC Person <"""+email_cc+""">
    MIME-Version: 1.0
    Content-type: text/html
    Subject: Admin Master Entry from user:"""+email_cc+"""

    Dear Admin,
    <br/>
    <p>This is an automatically generated email.</p>

    <p>Please Process the request</p>

    <p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
    <p>Regards</p>
    <p>Team IBIA</p>
    <p>Indian Biological Data Centre </p>

    """


            print(message)
            smtpserver.sendmail(email_from, email_to + [email_cc], message)
            smtpserver.close()
            print("mail send")
            messages.add_message(request, messages.SUCCESS, 'Request successfully submitted and email sent to IBIA database administrator to add the metadata.') #showing a success message

            return redirect('master_value_bulk')
    else:
        form = AdminMasterTableBulkForm()

    context = {'form': form, 'imaging_types_arr': imaging_types_arr}
    return render(request,'file_upload1/AdminMasterTableBulk.html', context)

@login_required
@csrf_exempt
def createInstrumentTypeTableBulk(request):
    context = {}
    print(dict(request.POST))
    userid = str(request.user.pk)
    print(userid)

    imaging_types_master_list = imaging_types.objects.all().values()
    imaging_types_arr = {}

    for img_type in imaging_types_master_list:
        img_id = img_type['Imaging_Type_ID']
        img_nm = img_type['Imaging_Type']
        imaging_types_arr[img_id] = img_nm

    print(imaging_types_arr)

    if request.method == 'POST':
        form = InstrumentTypeBulkForm(request.POST, request.FILES)

        if form.is_valid():
            excel_file = request.FILES['Instrument_file']
            wb = load_workbook(excel_file)
            sheet = wb.active

             # Get the maximum number of columns from the first row
            max_columns = len([cell for cell in sheet[1] if cell.value is not None])

            # Validate data
            errors = []
            for row_idx, row in enumerate(sheet.iter_rows(min_row=2, max_col=max_columns, values_only=False), start=2):
                # Check if the entire row is empty
                if all(cell.value is None or cell.value == '' for cell in row):
                    break

                for col_idx, cell in enumerate(row, start=1):
                    if col_idx <= max_columns and (cell.value is None or cell.value == ''):
                        errors.append(f"Row {row_idx}, Column {col_idx} is empty.")

            if errors:
                for error in errors:
                    messages.error(request, error)
                return redirect('instrument_value_bulk')

            Instrument_file = request.FILES['Instrument_file']
            filename = Instrument_file.name

            # Create the base filename
            base_filename = f'{userid}_Files.xlsx'

            # Construct the full path to the file
            file_dir = os.path.join(settings.MEDIA_ROOT, 'Master_Instrument')
            os.makedirs(file_dir, exist_ok=True)  # Ensure the directory exists

            base_filepath = os.path.join(file_dir, base_filename)

            # Check if the file already exists
            if os.path.exists(base_filepath):
                # Get the count of existing files with the same base filename
                count = 1
                while os.path.exists(os.path.join(file_dir, f'{userid}_Files_{count}.xlsx')):
                    count += 1

                # Append the count to the filename
                new_filename = f'{userid}_Files_{count}.xlsx'
            else:
                # If the file doesn't exist, use the base filename
                new_filename = base_filename

            # Save the uploaded file with the new name
            new_filepath = os.path.join(file_dir, new_filename)
            with open(new_filepath, 'wb') as destination:
                for chunk in Instrument_file.chunks():
                    destination.write(chunk)

            df = pd.read_excel(new_filepath)

            # Check for blank values in the DataFrame
            if df.isnull().values.any():
                messages.error(request, 'Error: Blank values are not allowed.')
                return redirect('instrument_value_bulk')

            # Iterate over each row in the DataFrame and create instances in the database
            instances = []
            for index, row in df.iterrows():
                instance = InstrumentType(
                    user=request.user,
                    Imaging_Type_ID_id=row['Imaging Type ID'],
                    Equipment_Name=row['Instrument Name'],
                    Equipment_Type=row['Instrument Type'],
                    Manufacturer=row['Instrument Manufacturer'],
                    Model=row['Instrument Model'],
                    status='Pending',
                    Instrument_file=f'Master_Instrument/{new_filename}',
                    Instrument_filename=new_filename,
                )
                instances.append(instance)

            InstrumentType.objects.bulk_create(instances)


        smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.ehlo()
        smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
        #    print("email")
        username = SimpleLazyObject(request.user)
        email_to=['ibiasupport@ibdc.rcb.res.in','mayuri.jain@ibdc.rcb.res.in']
        email_cc=request.user.email
        message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+", ".join(email_to)+""">
Cc: CC Person <"""+email_cc+""">
MIME-Version: 1.0
Content-type: text/html
Subject: Instrument Type Bulk Entry from user:"""+email_cc+"""

Dear Admin,
<br/>
<p>This is an automatically generated email.</p>

<p>Please Process the request</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""


        print(message)
        smtpserver.sendmail(email_from, email_to + [email_cc], message)
        smtpserver.close()
        print("mail send")
        messages.add_message(request, messages.SUCCESS, 'Request successfully submitted and email sent to IBIA database administrator to add the metadata.') #showing a success message

        return redirect('instrument_value_bulk')
    else:
        form = InstrumentTypeBulkForm()

    context = {'form': form, 'imaging_types_arr': imaging_types_arr}
    return render(request,'file_upload1/InstrumentTypeInsertBulk.html', context)

@login_required
@csrf_exempt
def images_url(request, study_id):
    context={}
    userid=str(request.user.pk)
    print(userid)
    sid = study_id
    s_form = StudyForm()
    imaging_types_arr_final = dict()
    study_data_browse_arr  = Study.objects.all().values('id','study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date','submitter_status').filter(user_id=userid, study_id=sid, db_status='D')
    imaging_types_arr  = imaging_types.objects.all().values('Imaging_Type_ID', 'Imaging_Type')

    #exp_images_mdcheck_status_arr  = experiments_distinct_fields.objects.all().values('Study_ID', 'image_validation_status').filter(user_id=userid,image_validation_status='Ok').distinct()
    study_data_browse_arr2 = Study.objects.all().values('study_id').filter(user_id=userid, study_id=sid, db_status='D')

    study_with_ok_ids_arr = []
    for study_id in study_data_browse_arr2:
        study_id_f = study_id['study_id']
        study_with_ok_ids_arr.append(study_id_f)

    #print(study_with_ok_ids_arr)
    num = 120 # define the length of the string
    url_ran_str_img = ''
    url_ran_str_rec = ''
    url_ran_str_id = ''

    share_data_arr  = share_data.objects.all().values().filter(user_id=userid, Study_ID=sid, db_status='D',user_status='A')
    # print(share_data_arr[0]['Study_ID'])

    #print(share_data_arr)
    #print(sid)
    #print(sid_db)

    if share_data_arr:
        sid_db = share_data_arr[0]['Study_ID']
        url_ran_str_img = share_data_arr[0]['images_url_string']
        url_ran_str_rec = share_data_arr[0]['record_url_string']
        url_ran_str_id = share_data_arr[0]['id']
        # print(url_ran_str_id)
    else:
        url_ran_str_img = ''.join(secrets.choice(string.ascii_letters + string.digits) for x in range(num))
        # Print the Secure string with the combonation of letters and digits
        #print("Secure random string is :"+ str(url_ran_str_img))

        url_ran_str_rec = ''.join(secrets.choice(string.ascii_letters + string.digits) for x in range(num))
        # Print the Secure string with the combonation of letters and digits
        #print("Secure random string is :"+ str(url_ran_str_rec))
        # share_data.objects.create(Study_ID=sid, images_url_string=url_ran_str_img, record_url_string=url_ran_str_rec, user_id=userid)

        share_data_instance = share_data.objects.create(
            Study_ID=sid,
            images_url_string=url_ran_str_img,
            record_url_string=url_ran_str_rec,
            user_id=userid
        )

        url_ran_str_id = share_data_instance.pk

    ##### Research Imaging Type ID, Imaging Name #########
    for img_tp in imaging_types_arr:
        img_id = img_tp['Imaging_Type_ID']
        img_nm = img_tp['Imaging_Type']
        imaging_types_arr_final[img_id] = img_nm

    context = {'url_ran_str_id':url_ran_str_id,'url_ran_str_img': url_ran_str_img, 'url_ran_str_rec': url_ran_str_rec, 'imaging_types_arr': imaging_types_arr_final, 'imaging_types': imaging_types_arr, 'study_data_browse': study_data_browse_arr, 'img_val_status_arr': study_with_ok_ids_arr}
    return render (request, 'file_upload1/images_url.html', context)

@login_required
@csrf_exempt
def study_deactivate_share(request, pk):
    userid = str(request.user.pk)
    print("User ID:", userid)
    sid = pk  # Assuming pk is the Study_ID
    print("Study ID:", sid)

    try:
        # Use filter to get all records that match the user_id and Study_ID
        records_to_update = share_data.objects.filter(user_id=userid, Study_ID=sid, user_status='A')

        if records_to_update.exists():
            # Update the user_status for all matching records to 'D'
            updated_count = records_to_update.update(user_status='D')

            # Display success message to the user
            messages.success(request, f"Successfully deactivated {updated_count} link(s).")
        else:
            # If no records found
            messages.warning(request, "No active links found to deactivate.")

    except Exception as e:
        # If an error occurs, handle it
        messages.error(request, f"An error occurred: {str(e)}")

    # Redirect to the page or template where you want to show the result
    return render(request, 'file_upload1/images_url.html')

############################################################################
### DICOM Visualizer Code
############################################################################

def secure_image(request, patientid):

    if not request.user.is_authenticated:
        return HttpResponseForbidden("Login required")

    try:
        patientid = signing.loads(patientid)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid URL")

    #full_path = os.path.join(settings.BASE_DIR, clean_path)

    if not os.path.exists(patientid):
        return HttpResponseBadRequest("File not found")

    return FileResponse(open(patientid, 'rb'), content_type='image/png')

# --------------------------------------------------
# Natural sorting helper (VERY IMPORTANT)
# --------------------------------------------------
def natural_sort_key(text):
    """
    Sort filenames in human order:
    Pt_1_2.dcm < Pt_1_10.dcm < Pt_1_100.dcm
    """
    return [int(t) if t.isdigit() else t.lower()
            for t in re.split(r'(\d+)', text)]

# -------------------------------
# Step 1: List all patients
# -------------------------------
@login_required
@csrf_exempt
def patient_list(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM patients_new")
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
    return render(request, 'file_upload1/patient_list.html', {'columns': columns, 'rows': rows})

# -------------------------------
# Step 2: Show DICOM tags for one patient
# -------------------------------
@login_required
@csrf_exempt
def patient_detail(request, patientid):
    #dicom_folder = os.path.join(MEDIA_ROOT, patientid)
    try:
        patientid = signing.loads(patientid)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid or tampered URL")

    dicom_folder = patientid
    #print(dicom_folder)
    dicom_data = []

    fields = [
        "DICOM Image Name", "SOPInstanceUID", "StudyInstanceUID", "SeriesInstanceUID", "PatientID",
        "PatientSex", "PatientBirthDate", "PatientPosition", "Modality", "KVP",
        "XRayTubeCurrent", "Exposure", "ExposureTime", "SliceThickness", "SliceLocation",
        "ImagePositionPatient", "ImageOrientationPatient", "ConvolutionKernel",
        "CTDIvol", "StudyDate", "SeriesDescription"
    ]

    if os.path.exists(dicom_folder):
        # ✅ NATURAL SORTING APPLIED HERE
        dicom_files = sorted(
            os.listdir(dicom_folder),
            key=natural_sort_key
        )
        for filename in dicom_files:
            if filename.lower().endswith('.dcm'):
                file_path = os.path.join(dicom_folder, filename)
                try:
                    ds = pydicom.dcmread(file_path)
                    row = {}
                    row["DICOM Image Name"] = filename
                    row["thumbnail"] = f"{patientid}/png/{filename.replace('.dcm', '.png')}"
                    for field in fields:
                        if field == "DICOM Image Name":
                            continue
                        value = getattr(ds, field, '')
                        if isinstance(value, (list, tuple)):
                            value = ', '.join(map(str, value))
                        row[field] = value
                        #print(row)
                        #print(value)
                    # Save DICOM file path
                    row['file_path'] = f"{patientid}/{filename}"
                    #print(patientid)
                    #print(filename)
                    dicom_data.append(row)
                except Exception as e:
                    print(f"Failed to read {filename}: {e}")

    # Search filters
    search_modality = request.GET.get('modality', '').upper()
    search_studydate = request.GET.get('studydate', '')
    search_seriesdesc = request.GET.get('seriesdesc', '').lower()

    if search_modality:
        dicom_data = [d for d in dicom_data if d['Modality'].upper() == search_modality]
    if search_studydate:
        dicom_data = [d for d in dicom_data if search_studydate in str(d['StudyDate'])]
    if search_seriesdesc:
        dicom_data = [d for d in dicom_data if search_seriesdesc in str(d['SeriesDescription']).lower()]

    # Pagination: 15 rows per page
    paginator = Paginator(dicom_data, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    print(patientid)

    return render(request, 'file_upload1/patient_detail.html', {
        'page_obj': page_obj,
        'fields': fields,
        'patientid': patientid,
        'search_modality': search_modality,
        'search_studydate': search_studydate,
        'search_seriesdesc': search_seriesdesc
    })

# Step 3: Preview DICOM images
# -------------------------------
@login_required
@csrf_exempt
def preview_image(request, patientid):
    #dicom_folder = os.path.join(settings.MEDIA_ROOT, patientid)
    #patientid = ''
    try:
        patientid = signing.loads(patientid)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid or tampered URL")

    dicom_folder = patientid
    #print(dicom_folder)
    output_folder = os.path.join(patientid, 'png')
    #print(output_folder)
    os.makedirs(output_folder, exist_ok=True)

    images = []

    if os.path.exists(dicom_folder):
        for filename in sorted(os.listdir(dicom_folder)):
            if filename.lower().endswith('.dcm'):
                png_filename = filename.replace('.dcm', '.png')
                png_path = os.path.join(output_folder, png_filename)
                dicom_path = os.path.join(dicom_folder, filename)
                if not os.path.exists(png_path):
                    try:
                        ds = pydicom.dcmread(dicom_path)
                        pixel_array = ds.pixel_array

                        # Normalize pixel values to 0-255
                        pixel_array = pixel_array.astype(float)
                        pixel_array -= pixel_array.min()
                        pixel_array /= pixel_array.max()
                        pixel_array *= 255.0
                        pixel_array = pixel_array.astype(np.uint8)

                        # Convert to PIL image
                        img = Image.fromarray(pixel_array)
                        img.save(png_path)
                        images.append(f"{patientid}/png/{png_filename}")
                        #images.append(f"{png_filename}")
                    except Exception as e:
                        print(f"Failed to process {filename}: {e}")
                else:
                    images.append(f"{patientid}/png/{png_filename}")
                    #images.append(f"{png_filename}")
    images.sort(key=lambda x: int(re.search(r'_(\d+)\.png$', x).group(1)))## Slice-wise sorting...
    return render(request, 'file_upload1/preview_image.html', {
        'patientid': patientid,
        'images': images
    })

# -------------------------------

@login_required
@csrf_exempt
def slice_viewer(request, patientid):
    # Folder path where PNGs are stored
    try:
        patientid = signing.loads(patientid)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid or tampered URL")

    print('Entered Slice Viewer section...')
    #png_folder = os.path.join("media", patientid, "png")
    png_folder = os.path.join(patientid, "png")
    #print('PNG folder'+png_folder)

    images = []
    def numeric_key(filename):
        numbers = re.findall(r'\d+', filename)
        return int(numbers[-1]) if numbers else 0

    if os.path.exists(png_folder):
        # Collect all PNG image paths
        for filename in sorted(os.listdir(png_folder), key=numeric_key):
            if filename.lower().endswith(".png"):
                images.append(f"{patientid}/png/{filename}")

    #print(images)
    return render(request, "file_upload1/slice_viewer.html", {
        "patientid": patientid,
        "images": images
    })

# --------------------------------------------------
# Step 5: EXPORT FULL CSV (ALL DICOM FILES)
# --------------------------------------------------
@login_required
@csrf_exempt
def export_dicom_csv(request, patientid):
    #dicom_folder = os.path.join(MEDIA_ROOT, patientid)
    if not request.user.is_authenticated:
        return HttpResponseForbidden()

    try:
        patientid = signing.loads(patientid, max_age=600)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid or expired link")
    dicom_folder = patientid

    fields = [
        "DICOM Image Name",
        "SOPInstanceUID", "StudyInstanceUID", "SeriesInstanceUID",
        "PatientID", "PatientSex", "PatientBirthDate",
        "PatientPosition", "Modality", "KVP",
        "XRayTubeCurrent", "Exposure", "ExposureTime",
        "SliceThickness", "SliceLocation",
        "ImagePositionPatient", "ImageOrientationPatient",
        "ConvolutionKernel", "CTDIvol",
        "StudyDate", "SeriesDescription"
    ]

    safe_filename = os.path.basename(patientid.rstrip("/"))

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = (
        f'attachment; filename="{safe_filename}_dicom_tags.csv"'
    )

    writer = csv.writer(response)
    writer.writerow(fields)

    if os.path.exists(dicom_folder):
        for filename in sorted(os.listdir(dicom_folder), key=natural_sort_key):
            if filename.lower().endswith(".dcm"):
                ds = pydicom.dcmread(os.path.join(dicom_folder, filename))
                row = [filename]

                for field in fields[1:]:
                    value = getattr(ds, field, "")
                    if isinstance(value, (list, tuple)):
                        value = ", ".join(map(str, value))
                    row.append(value)

                writer.writerow(row)

    return response


# --------------------------------------------------
# Step 6: EXPORT FULL EXCEL (ALL DICOM FILES)
@login_required
@csrf_exempt
def export_dicom_excel(request, patientid):
    #dicom_folder = os.path.join(settings.MEDIA_ROOT, patientid)
    if not request.user.is_authenticated:
        return HttpResponseForbidden()

    try:
        patientid = signing.loads(patientid, max_age=600)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid or expired link")

    dicom_folder = patientid

    safe_filename = os.path.basename(patientid.rstrip("/"))

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = (
        f'attachment; filename="{safe_filename}_dicom_tags.xlsx"'
    )

    wb = Workbook()
    ws = wb.active
    ws.title = "DICOM Tags"

    fields = [
        "DICOM Image Name",
        "SOPInstanceUID", "StudyInstanceUID", "SeriesInstanceUID",
        "PatientID", "PatientSex", "PatientBirthDate",
        "PatientPosition", "Modality", "KVP",
        "XRayTubeCurrent", "Exposure", "ExposureTime",
        "SliceThickness", "SliceLocation",
        "ImagePositionPatient", "ImageOrientationPatient",
        "ConvolutionKernel", "CTDIvol",
        "StudyDate", "SeriesDescription"
    ]

    ws.append(fields)  # header row

    if os.path.exists(dicom_folder):
        dicom_files = sorted(os.listdir(dicom_folder), key=natural_sort_key)

        for filename in dicom_files:
            if not filename.lower().endswith(".dcm"):
                continue

            try:
                ds = pydicom.dcmread(os.path.join(dicom_folder, filename))
                row = []

                for field in fields:
                    if field == "DICOM Image Name":
                        value = filename
                    else:
                        value = getattr(ds, field, "")

                    # ✅ CRITICAL FIX (THIS SOLVES YOUR ERROR)
                    if isinstance(value, (list, tuple)):
                        value = ", ".join(map(str, value))
                    elif value is None:
                        value = ""
                    else:
                        value = str(value)

                    row.append(value)

                ws.append(row)

            except Exception as e:
                print(f"Skipping {filename}: {e}")

    wb.save(response)
    return response



# Step 7: EXPORT FULL Copy (ALL DICOM FILES)
@login_required
@csrf_exempt
def export_dicom_copy(request, patientid):
    #dicom_folder = os.path.join(settings.MEDIA_ROOT, patientid)
    if not request.user.is_authenticated:
        return HttpResponseForbidden()

    try:
        patientid = signing.loads(patientid, max_age=600)
    except signing.BadSignature:
        return HttpResponseBadRequest("Invalid or expired link")

    dicom_folder = patientid

    fields = [
        "DICOM Image Name",
        "SOPInstanceUID", "StudyInstanceUID", "SeriesInstanceUID",
        "PatientID", "PatientSex", "PatientBirthDate",
        "PatientPosition", "Modality", "KVP",
        "XRayTubeCurrent", "Exposure", "ExposureTime",
        "SliceThickness", "SliceLocation",
        "ImagePositionPatient", "ImageOrientationPatient",
        "ConvolutionKernel", "CTDIvol",
        "StudyDate", "SeriesDescription"
    ]

    response = HttpResponse(content_type="text/plain")

    # header
    response.write("\t".join(fields) + "\n")

    if os.path.exists(dicom_folder):
        dicom_files = sorted(os.listdir(dicom_folder), key=natural_sort_key)

        for filename in dicom_files:
            if not filename.lower().endswith(".dcm"):
                continue

            try:
                ds = pydicom.dcmread(os.path.join(dicom_folder, filename))
                row = []

                for field in fields:
                    if field == "DICOM Image Name":
                        value = filename
                    else:
                        value = getattr(ds, field, "")

                    if isinstance(value, (list, tuple)):
                        value = ", ".join(map(str, value))
                    value = str(value)

                    row.append(value)

                response.write("\t".join(row) + "\n")

            except Exception:
                continue

    return response


