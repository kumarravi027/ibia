from xml.dom import ValidationErr
from django.db import models
from django.db.models import Q, Count
from django.http import response
from django.http.response import JsonResponse
from django.views.generic.edit import UpdateView
from file_upload1.forms import (
    ProjectForm, StudyForm,TreatmentFormSetHelper,TreatmentForms,SampleForm,ExperimentForm,SlideForms,SlideFormSetHelper,ObservationForm,SampleExcelUploadForm,ExperimentFormFinal)
from django.shortcuts import render,redirect
from django.core.files.storage import FileSystemStorage
from django.conf import settings
#from django.core.files.storage import FileSystemStorage
from django.contrib.auth.decorators import login_required
from users.models import Profile, Organization, Country
from .models import (
    Treatment,Slide, Project,Study,Experiment,Observation,study_info,samples_master,research_domain,imaging_types,sample_excel_file_upload_download,samples_common_fields,experiments_master,experiments_common_fields,users_ftp_acc_info)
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


import openpyxl
from django.forms import ModelChoiceField
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl import load_workbook
import psycopg2
# importing regex module
import re

email_from = 'support-ibia@ibdc.rcb.res.in','IBDC Support'



#TraitFormSet= modelformset_factory(model= Trait,form=TraitForms, min_num=1, extra=0) #initializing the formsets for trait and treatment
TreatmentFormSet= modelformset_factory(model=Treatment, form=TreatmentForms, min_num=1, extra=0)
treatment_helper=TreatmentFormSetHelper()#initialising the helpers for the above 2 formsets
SlideFormSet= modelformset_factory(model=Slide, form=SlideForms, min_num=1, extra=0)
slide_helper=SlideFormSetHelper()#initialising the helpers for the above 2 formsets
#trait_helper=TraitFormSetHelper()#the formsethelpers are required for custom layouts and keeping the form_tag as False


@login_required
@csrf_exempt
def meta_form(request):#### Project Form Data Submission
    userid=str(request.user.pk)
    print(userid)
    if request.method=='POST':     
        print('Ck1')   
        s_form=ProjectForm(request.POST, request.FILES)       
                #to prevent the overwritting of preexisting objects queryset is set as none()
        t_form=TreatmentFormSet(request.POST, prefix='TreatmentForms', queryset=Treatment.objects.none())        

        #need to write code to process each form in the trait and treatment formset
        if s_form.is_valid() and t_form.is_valid():
            session_dictionary={} #not in use currently can remove it
            print('Ck2')   
            form_processed=s_form.save(commit=False) #saving an instance of the form for post submission processing        

            #form_processed.user=request.user
            form_processed.user_id=userid# AS            

            new_pk=''
            #saving the project form (need to do this before saving the treatment and trait objects)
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

            #treatment forms
            treatment_formset_instances=t_form.save(commit=False)
            for i in treatment_formset_instances:
                print(i)
                i.project=Project.objects.get(project_id=form_processed.project_id) #saving the FK
                i.save()

            messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Project Data.'+'The Unique Project Id is : '+"'"+str(form_processed.project_id)+"'") #showing a success message
            return redirect('study_upload') #url of the Step2 generate CSV template 
        else:
            #print('Ck3')   
            print(s_form.errors.as_data())
    else:        
        s_form=ProjectForm()
        t_form=TreatmentFormSet(prefix='TreatmentForms', queryset=Treatment.objects.none())
        #trait_form=TraitFormSet(prefix='TraitForms', queryset=Trait.objects.none())
        #other_form=OtherFieldsForm
    return render (request, 'file_upload1/meta_upload.html', {'project_form':s_form, 'treatment_form':t_form, 'treatment_helper':treatment_helper})

@login_required
@csrf_exempt
def project_display(request):### Project Data Display
    context={}    
    userid=str(request.user.pk)
    print(userid)
    rs_dmn_arr = dict()
    project_data_browse_arr  = Project.objects.all().values('project_id', 'Project_Title', 'Thumnail_Image', 'Description', 'publication', 'funder', 'funder', 'ethics_statement', 'additional_information').filter(user_id=userid)
    research_domain_arr  = research_domain.objects.all().values('Research_Domain_ID', 'Research_Domain_Name')

    ##### Research Domain ID, Name Array #########
    for res_dom in research_domain_arr:
        dmn_id = res_dom['Research_Domain_ID']
        dmn_nm = res_dom['Research_Domain_Name']
        rs_dmn_arr[dmn_id] = dmn_nm

    context = {'rs_dmn_arr': rs_dmn_arr, 'sample_fields': research_domain_arr, 'project_data_browse': project_data_browse_arr} 
    return render (request, 'file_upload1/project_display.html', context)


@login_required
@csrf_exempt
def download_sample_ids(request):### Sample IDs and Sample Identifiers Data Display
    context={}    
    userid=str(request.user.pk)
    print(userid)
    exl_fnm_arr = dict()
    samples_common_fields_arr  = samples_common_fields.objects.all().values('Study_ID').distinct('Study_ID').filter(user_id=userid)
    #research_domain_arr  = research_domain.objects.all().values('Research_Domain_ID', 'Research_Domain_Name')
    fld_nms = 'Sample ID#Sample Identifier'

    for study_id_arr in samples_common_fields_arr:
        study_id = study_id_arr['Study_ID']
        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="'+ str(study_id) + '.xlsx"'
        ex_fn = str(study_id) + '.xlsx'
        exl_fnm_arr[study_id] = ex_fn
        print('Excel file name: '+ex_fn)
        wb = Workbook()
        ws = wb.active
        ws.title = "Study ID- " + str(study_id)
                
        ### Print headers in Excel file
        fld_nms_hd = fld_nms.split("#")    
        ws.append(fld_nms_hd) 

        sample_identf_ids_arr = samples_common_fields.objects.filter(Study_ID=study_id).values('Sample_Identifier', 'Sample_ID_Display').order_by('Sample_ID_Display')
        for sample_identf_ids in sample_identf_ids_arr:
            sample_id = sample_identf_ids['Sample_ID_Display']
            sample_identf = sample_identf_ids['Sample_Identifier']
            #print(sample_id,sample_identf)
            ws.append([sample_id,sample_identf])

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
    gen_excel_files_arr  = sample_excel_file_upload_download.objects.values('study_id', 'sample_excel_file_nm', 'file_status').filter(user_id=userid)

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
def meta_form1(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = StudyForm()
    proj_fields_arr = Project.objects.all().values('project_id','id').filter(user_id=userid)
    img_arr = imaging_types.objects.all().values('Imaging_Type', 'Domain_ID', 'Imaging_Type_ID', 'Imaging_Type_Abbreviation').order_by('Imaging_Type')
    context = {'study_form': s_form, 'img_arr': img_arr, 'study_fields': proj_fields_arr,'modality_subtype_choices': Study.MODALITY_SUBTYPE_CHOICES}
    
    if request.method == 'POST':        
        s_form = StudyForm(request.POST)         
        print(s_form.errors)       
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
            img_typ_rw = request.POST.get('Imaging_Type_ID','')
            print(img_typ_rw)
            img_typ_arr1 = img_typ_rw.split("#")
            print(img_typ_arr1)
            #img_typ_id = 
            form_processed.Imaging_Type_ID_id = int(img_typ_arr1[0])
            img_abbrev = img_typ_arr1[2]            
            pid = project_id.split("#")            
            pid_final = int(pid[0])         
           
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
            
            #print(form_processed.Imaging_Type)
            form_processed.user_id = userid            
            form_processed.title = title
            form_processed.summary = summary
            form_processed.keywords = keywords            
            form_processed.modality_subtype = modality_subtype
            form_processed.participant = participant
            form_processed.release_date = release_date
            #print(img_typ_id)
            #print(form_processed)
            #print(s_form.errors) 
            form_processed.save()
            
            #print(f"Generated study_id: {form_processed.study_id}")             
            #print("Form saved successfully.")

            messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Study Data.' + 'The Unique Study Id is: ' + "'" + str(form_processed.study_id) + "'")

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
    study_data_browse_arr  = Study.objects.all().values('study_id', 'project', 'title', 'summary', 'keywords', 'Imaging_Type_ID', 'modality_subtype', 'participant', 'release_date').filter(user_id=userid)
    imaging_types_arr  = imaging_types.objects.all().values('Imaging_Type_ID', 'Imaging_Type')

    ##### Research Imaging Type ID, Imaging Name #########
    for img_tp in imaging_types_arr:
        img_id = img_tp['Imaging_Type_ID']
        img_nm = img_tp['Imaging_Type']
        imaging_types_arr_final[img_id] = img_nm

    context = {'imaging_types_arr': imaging_types_arr_final, 'imaging_types': imaging_types_arr, 'study_data_browse': study_data_browse_arr} 
    return render (request, 'file_upload1/study_display.html', context)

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
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title').filter(user_id=userid)
    sample_fields_arr  = samples_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_Name')
    context = {'db_data': stud_arr, 'sample_fields': sample_fields_arr}        

    ### Code to generate sample excel template file (based on users choice selection)
    if request.method=='POST' and 'generate_template' in request.POST:
        s_form = SampleForm(request.POST)         
        print(s_form.errors)       
        form_processed = s_form.save(commit=False)         

        #need to write code to process each form in the trait and treatment formset
        if s_form.is_valid():
            print("Form Valid, OK")            
            study_id_rw = request.POST["study_id"]  
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            proj_rw = study_id_arr[0]
            proj_arr = Project.objects.get(id=proj_rw)         
            img_id_final = study_id_arr[2]
            #print(img_id_final)
            #print(proj_arr.project_id)
            project_id = proj_arr.project_id
            print('Project ID: ' + project_id)
            
            common_fields_arr = samples_master.objects.filter(Imaging_Type_ID='54').values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_ID').values()
            imaging_type_sp_fields = request.POST.getlist('imaging_type_sp_fields','')

            img_sp_fields_arr = samples_master.objects.filter(Imaging_Type_ID=img_id_final).values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID')

            #print(study_id_arr)
            print('Study ID: ' + study_id_final)
            #print(common_fields_arr)
            
            fld_ids = "P#S"
            fld_nms = 'Project ID#Study ID'
            info_lvl = "1#1"
            mn_stat = "1#1"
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
            response['Content-Disposition'] = 'attachment; filename="SM_' + project_id + '_' + study_id_final + '.xlsx"'
            ex_fn = 'SM_' + project_id + '_' + study_id_final + '.xlsx'
            print('Excel file name: '+ex_fn)
            wb = Workbook()
            ws = wb.active
            ws.title = "IBIA Sample Batch Data Submission Template"            
            
            ### Print headers in Excel file
            fld_nms_hd = fld_nms.split("#")
            uniq_codes_hd = uniq_codes.split(";")
            ws.append(uniq_codes_hd)
            ws.append(fld_nms_hd)          

            ########### Handling input data from fields common to all imaging types  ##########
            
            organism_name_arr = request.POST.getlist('organism_name[]')
            taxon_id_arr = request.POST.getlist('taxon_id[]')
            source_organ_arr = request.POST.getlist('source_organ[]')
            laterality_arr = request.POST.getlist('laterality[]')
            source_tissue_arr = request.POST.getlist('source_tissue[]')
            cell_line_arr = request.POST.getlist('cell_line[]')
            images_num_arr = request.POST.getlist('images_num[]')
            sample_dentifier_local = ''
            print('\nCommon Information Type Fields Array:\n')
            print(organism_name_arr,taxon_id_arr,source_organ_arr,laterality_arr,source_tissue_arr,cell_line_arr,images_num_arr)
            #print(len(organism_name))
            for i in range(len(organism_name_arr)):                
                print('\nCommon Information Type '+str(i)+':\n')                
                images_num = int(images_num_arr[i])
                #print(images_num)
                for img_no in range(images_num):
                    #print(img_no)
                    print(project_id,study_id_final,sample_dentifier_local,organism_name_arr[i],taxon_id_arr[i],source_organ_arr[i],laterality_arr[i],source_tissue_arr[i],cell_line_arr[i],images_num_arr[i])
                    ws.append([project_id,study_id_final,sample_dentifier_local,organism_name_arr[i],taxon_id_arr[i],source_organ_arr[i],laterality_arr[i],source_tissue_arr[i],cell_line_arr[i],images_num_arr[i]])


            print('\n')
                        
            # Save the workbook to the HttpResponse
            wb.save(response)
            wb.save('media/tmp_sample_templates/' + ex_fn)

            uploaded_file_url = ex_fn

            #sample_excel_file_upload_download.objects.create(study_id=study_id_final,sample_excel_file_nm=ex_fn,file_status='Generated',user_id=userid)

            context = {'db_data': stud_arr, 'sample_fields': sample_fields_arr, 'uploaded_file_url': uploaded_file_url} 

            # fs = FileSystemStorage()
            # filename = form_processed.save(ex_fn)
            # uploaded_file_url = fs.url(filename)

            #return render(request, 'file_upload1/meta_upload2.html', context)
            
            return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)
            
            # print(f"Generated study_id: {form_processed.study_id}")             
            # print("Form saved successfully.")
            
            # messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Sample Data.'+'The Unique Sample Id is : '+"'"+str(form_processed.sample_id)+"'") #showing a success message
            # return redirect('experiment_upload') #url of the Step2 generate CSV template 
    
    ### Code to upload sample excel template file and save data in the database
    elif request.method=='POST' and 'upload_template_data' in request.POST:
        s_form = SampleExcelUploadForm(request.POST)         
        print(s_form.errors)       
        form_processed = s_form.save(commit=False)         

        #need to write code to process each form in the trait and treatment formset
        if s_form.is_valid():
            print("Form Valid, OK")            
            study_id_rw = request.POST["study_id_excel"] 
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            sample_data_file_name = request.FILES["sample_data"]  
            print(study_id_rw)
            print(study_id_final)
            print(sample_data_file_name)
            form_processed.Study_Reference_ID = study_id_final
            form_processed.sample_excel_file = sample_data_file_name
            excel_file = request.FILES["sample_data"]
            form_processed.user_id = userid 
            wb = openpyxl.load_workbook(excel_file)
            sh = wb.active
            #print(worksheet)
            #max_col = worksheet.max_column
 
            excel_data = list()


            #print('F_IDs: ' + sh.cell(row=1, column=1).value)## Field IDs
            #print('IL: ' + sh.cell(row=1, column=2).value)## Information Level
            #print('MS: ' + sh.cell(row=1, column=3).value)## Mandatory Status

            static_vals = sh.cell(row=1, column=1).value + ';' + sh.cell(row=1, column=2).value + ';' + sh.cell(row=1, column=3).value
            print(static_vals)
            static_vals_arr = static_vals.split(';')            
            
            vls = ''
            

            # iterate through excel and display data
            for i in range(1, sh.max_row+2):
                if i >= 3:
                    row_data = list() 
                    print("\n#####  #####  ###### ######\t" + str(i))
                    #print("Row ", i, " data :")
                    if sh.cell(row=i, column=1).value is not None:
                        Field_values_list = ''
                        for j in range(1, sh.max_column+1):
                            cell_obj = sh.cell(row=i, column=j)   
                            Field_values_list = Field_values_list +  str(cell_obj.value) + '#'                   
                            print([str(j)], cell_obj.value, end="\t")

                        Field_values_list = re.sub(r"#$", "", Field_values_list)
                        print(Field_values_list)
                        prj_id = sh.cell(row=i, column=1).value
                        stdy_id = sh.cell(row=i, column=2).value

                        stdy_id_arr1 = stdy_id.split("S_")###### Prepared Sample ID to Display
                        print(stdy_id_arr1[0])
                        sampl_abbrev = stdy_id_arr1[0]
                        sampl_id_display = ''

                        try:
                            last_sample_id_tabl = samples_common_fields.objects.all().values('Sample_ID').order_by('-Sample_ID')[:1]
                            print(last_sample_id_tabl.values()[0]['Sample_ID'])
                            last_auto_gen_smpl_id = last_sample_id_tabl.values()[0]['Sample_ID']
                            sampl_id_display_pre = last_auto_gen_smpl_id + 10000000000 + 1
                            sampl_id_display = sampl_abbrev + 'SM_' + str(sampl_id_display_pre)
                            print(sampl_id_display)
                        except:
                            sampl_id_display_pre = 10000000000 + 1
                            sampl_id_display = sampl_abbrev + 'SM_' + str(sampl_id_display_pre)
                            print(sampl_id_display)

                        sampl_id = sh.cell(row=i, column=3).value                        
                        Organism_Name = sh.cell(row=i, column=4).value
                        Taxon_ID = sh.cell(row=i, column=5).value
                        Source_Organ = sh.cell(row=i, column=6).value
                        Laterality = sh.cell(row=i, column=7).value
                        Source_Tissue = sh.cell(row=i, column=8).value
                        Source_Cell = sh.cell(row=i, column=9).value
                        Number_of_Images = sh.cell(row=i, column=10).value
                        Field_ids_list = static_vals_arr[0]
                        #Field_values_list = '1#tst#2'
                        Field_info_level = static_vals_arr[1]
                        Field_mandat_status = static_vals_arr[2]
                        user_id = userid
                        #vls_1 = samples_common_fields(Project_ID=prj_id) + ',' + samples_common_fields(Project_ID=stdy_id) + ',' + samples_common_fields(Project_ID=sampl_id) + ', '
                        
                        ###### Insertion of data in "samples_common_fields" table of PostgreSQL

                        vls_1 = samples_common_fields.objects.create(Project_ID=prj_id, Study_ID=stdy_id, Sample_Identifier=sampl_id, Taxon_ID=Taxon_ID, Organism_Name=Organism_Name, Source_Organ=Source_Organ, Laterality=Laterality, Source_Tissue=Source_Tissue, Source_Cell=Source_Cell, Number_of_Images=Number_of_Images, Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, user_id=userid, Sample_ID_Display=sampl_id_display)
                        
                        # vls_1 = '("' + prj_id + '", "' + stdy_id + '", "' + str(sampl_id) + '"), '
                        #vls = vls + str(vls_1) + ', '
                        # # for j in range(1, sh.max_column+1):
                        # #     cell_obj = sh.cell(row=i, column=j)                        
                        # #     print([str(j)], cell_obj.value, end="\t")

            #vls = re.sub(r", $", "", vls)
            #print(vls)
            # sql = sql_pre + vls
            # print(sql)
            # # executing the sql statement
            # cursor.execute(sql)

            # # iterating over the rows and
            # # getting value from each cell in row
            # for row in worksheet.iter_rows():
            #     row_data = list()                
            #     for cell in row:                    
            #         row_data.append(str(cell.value))
            #         excel_data.append(row_data)

            # #print(excel_data)
            # #print(excel_data[:])
            # context2 = {"excel_data": excel_data}
            # context.update(context2)

            #return render (request, 'file_upload1/meta_upload4.html', context)

            messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Sample Data.'+'Please refer to Samples for Study ID: '+"'"+str(study_id_final)+"'") #showing a success message

            return redirect('sample_display')


            #form_processed.save()

    else:
        s_form=SampleForm()        
        #return render(request, 'file_upload1/meta_upload2.html', context)
        return render(request, 'file_upload1/meta_upload2_copy_sept27.html', context)
        

#@login_required
@csrf_exempt
def meta_form3(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    ftpusername=request.user.profile.ftp_username
    ftppassword=request.user.profile.ftp_password
    print
    projectaccession=''
    studyaccession=''
    s_form = SampleForm()
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title').filter(user_id=userid)
    exp_fields_arr  = experiments_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_Name')
    context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr}        

    ### Code to generate sample excel template file (based on users choice selection)
    if request.method=='POST' and 'generate_template' in request.POST:
        s_form = SampleForm(request.POST)         
        print(s_form.errors)       
        form_processed = s_form.save(commit=False)         

        #need to write code to process each form in the trait and treatment formset
        if s_form.is_valid():
            print("Form Valid, OK")            
            study_id_rw = request.POST["study_id"]  
            study_id_arr = study_id_rw.split('#')
            study_id_final = study_id_arr[1]
            proj_rw = study_id_arr[0]
            proj_arr = Project.objects.get(id=proj_rw)         
            img_id_final = study_id_arr[2]
            #print(img_id_final)
            #print(proj_arr.project_id)
            project_id = proj_arr.project_id
            print('Project ID: ' + project_id)
            
            common_fields_arr = experiments_master.objects.filter(Imaging_Type_ID='54').values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID').order_by('Field_ID').values()
            imaging_type_sp_fields = request.POST.getlist('imaging_type_sp_fields','')
            sample_identifier_arr = samples_common_fields.objects.filter(Study_ID=study_id_final).values('Sample_ID_Display','Sample_Identifier')

            ## Sample Identifier Assignment to Sample ID
            sample_identifier_arr_final =  dict()
            for sample_flds in sample_identifier_arr:
                #print(sample_flds['Sample_ID_Display'],sample_flds['Sample_Identifier'])
                sample_id = sample_flds['Sample_ID_Display']
                sample_dentifier = sample_flds['Sample_Identifier']
                sample_identifier_arr_final[sample_id] = sample_dentifier

            img_sp_fields_arr = experiments_master.objects.filter(Imaging_Type_ID=img_id_final).values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID')

            #print(study_id_arr)
            print('Study ID: ' + study_id_final)
            #print(common_fields_arr)
            
            fld_ids = "P#S#SM#SI#IFN#MD"
            fld_nms = 'Project ID#Study ID#Sample ID#Sample Identifier#Image File Name with Path#MD5 Checksum'
            info_lvl = "1#1#1#1#1#1"
            mn_stat = "1#1#1#1#1#1"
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
            response['Content-Disposition'] = 'attachment; filename="IBIA_exp_info_' + project_id + '_' + study_id_final + '.xlsx"'
            ex_fn = 'E_' + project_id + '_' + study_id_final + '.xlsx'
            print('Excel file name: '+ex_fn)
            wb = Workbook()
            ws = wb.active
            ws.title = "IBIA Experiments Batch Data Submission"            
            
            ### Print headers in Excel file
            fld_nms_hd = fld_nms.split("#")
            uniq_codes_hd = uniq_codes.split(";")
            ws.append(uniq_codes_hd)
            ws.append(fld_nms_hd)

            # Add data from the model
            #products = Product.objects.all()
            #for product in products:
            #    ws.append([product.name, product.price, product.quantity])            

            ########### Handling input data from fields common to all imaging types  ##########
            
            sample_ids = request.POST.getlist('sample_ids[]')
            #sample_ids_arr = sample_ids.split('\n')
            exp_design_arr = request.POST.getlist('exp_design[]')
            img_anno_arr = request.POST.getlist('img_anno[]')
            instrument_name_arr = request.POST.getlist('instrument_name[]')
            instrument_manufacturer_arr = request.POST.getlist('instrument_manufacturer[]')
            instrument_model_arr = request.POST.getlist('instrument_model[]')
            img_type_arr = request.POST.getlist('img_type[]')
            sample_dentifier_local = ''
            print('\nCommon Information Type Fields Array:\n')
            print(sample_ids,exp_design_arr,img_anno_arr,instrument_name_arr,instrument_manufacturer_arr,instrument_model_arr,img_type_arr)
            #print(len(organism_name))
            for i in range(len(exp_design_arr)):                
                print('\nCommon Information Type '+str(i)+':\n')   
                samp_ids = sample_ids[i].splitlines()              
                #images_num = int(samp_ids)
                #print(images_num)
                #for img_no in range(images_num):
                for samp_id in samp_ids:
                    #print(img_no)
                    print(project_id,study_id_final,samp_id,sample_identifier_arr_final[samp_id],'','',exp_design_arr[i],img_anno_arr[i],instrument_name_arr[i],instrument_manufacturer_arr[i],instrument_model_arr[i],img_type_arr[i])
                    ws.append([project_id,study_id_final,samp_id,sample_identifier_arr_final[samp_id],'','',exp_design_arr[i],img_anno_arr[i],instrument_name_arr[i],instrument_manufacturer_arr[i],instrument_model_arr[i],img_type_arr[i]])


            print('\n')
            ## Writing Project ID and Study ID in Excel template
            # for parti in range(num_part):
            #     #print(parti)
            #     #print(project_id,study_id_final)
            #     ws.append([project_id, study_id_final])
            
            # Save the workbook to the HttpResponse
            wb.save(response)
            wb.save('media/tmp_exp_templates/' + ex_fn)

            uploaded_file_url = ex_fn

            context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr, 'uploaded_file_url': uploaded_file_url} 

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

        #need to write code to process each form in the trait and treatment formset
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
            form_processed.user_id = userid 
            wb = openpyxl.load_workbook(excel_file)
            sh = wb.active
            #print(worksheet)
            #max_col = worksheet.max_column
 
            excel_data = list()

            #print('F_IDs: ' + sh.cell(row=1, column=1).value)## Field IDs
            #print('IL: ' + sh.cell(row=1, column=2).value)## Information Level
            #print('MS: ' + sh.cell(row=1, column=3).value)## Mandatory Status

            static_vals = sh.cell(row=1, column=1).value + ';' + sh.cell(row=1, column=2).value + ';' + sh.cell(row=1, column=3).value
            print(static_vals)
            static_vals_arr = static_vals.split(';')            
            
            vls = ''            

            # iterate through excel and display data
            for i in range(1, sh.max_row+2):
                if i >= 3:
                    row_data = list() 
                    print("\n#####  #####  ###### ######\t" + str(i))
                    #print("Row ", i, " data :")
                    if sh.cell(row=i, column=1).value is not None:
                        Field_values_list = ''
                        for j in range(1, sh.max_column+1):
                            cell_obj = sh.cell(row=i, column=j)   
                            Field_values_list = Field_values_list +  str(cell_obj.value) + '#'                   
                            print([str(j)], cell_obj.value, end="\t")

                        Field_values_list = re.sub(r"#$", "", Field_values_list)
                        print(Field_values_list)
                        prj_id = sh.cell(row=i, column=1).value
                        stdy_id = sh.cell(row=i, column=2).value

                        projectaccession=prj_id
                        studyaccession=stdy_id

                        stdy_id_arr1 = stdy_id.split("S_")###### Prepared Sample ID to Display
                        print(stdy_id_arr1[0])
                        sampl_abbrev = stdy_id_arr1[0]
                        exp_id_display = ''

                        try:
                            last_exp_id_tabl = experiments_common_fields.objects.all().values('Experiment_ID').order_by('-Experiment_ID')[:1]
                            print(last_exp_id_tabl.values()[0]['Experiment_ID'])
                            last_auto_gen_exp_id = last_exp_id_tabl.values()[0]['Experiment_ID']
                            exp_id_display_pre = last_auto_gen_exp_id + 10000000000 + 1
                            exp_id_display = sampl_abbrev + 'E_' + str(exp_id_display_pre)
                            print(exp_id_display)
                        except:
                            exp_id_display_pre = 10000000000 + 1
                            exp_id_display = sampl_abbrev + 'E_' + str(exp_id_display_pre)
                            print(exp_id_display)

                        sampl_id = sh.cell(row=i, column=3).value   
                        sample_dentifier = sh.cell(row=i, column=4).value                  
                        img_path = sh.cell(row=i, column=5).value
                        md5_checksum = sh.cell(row=i, column=6).value
                        experimental_design = sh.cell(row=i, column=7).value
                        images_annotations_desc = sh.cell(row=i, column=8).value
                        instrument_name = sh.cell(row=i, column=9).value
                        instrument_manufacturer = sh.cell(row=i, column=10).value
                        instrument_model = sh.cell(row=i, column=11).value                        
                        Field_ids_list = static_vals_arr[0]
                        #Field_values_list = '1#tst#2'
                        Field_info_level = static_vals_arr[1]
                        Field_mandat_status = static_vals_arr[2]
                        user_id = userid
                        #vls_1 = experiments_common_fields(Project_ID=prj_id) + ',' + experiments_common_fields(Project_ID=stdy_id) + ',' + experiments_common_fields(Project_ID=sampl_id) + ', '
                        
                        ###### Insertion of data in "experiments_common_fields" table of PostgreSQL

                        vls_1 = experiments_common_fields.objects.create(Project_ID=prj_id, Study_ID=stdy_id, Sample_ID=sampl_id, Sample_Identifier=sample_dentifier, images_fnm_path=img_path, images_md_checksum=md5_checksum, experimental_design=experimental_design, images_annotations_desc=images_annotations_desc, instrument_name=instrument_name, instrument_manufacturer=instrument_manufacturer, instrument_model=instrument_model, Field_ids_list=Field_ids_list, Field_values_list=Field_values_list, Field_info_level=Field_info_level, Field_mandat_status=Field_mandat_status, user_id=userid, Experiment_ID_Display=exp_id_display)
                        
                        # vls_1 = '("' + prj_id + '", "' + stdy_id + '", "' + str(sampl_id) + '"), '
                        #vls = vls + str(vls_1) + ', '
                        # # for j in range(1, sh.max_column+1):
                        # #     cell_obj = sh.cell(row=i, column=j)                        
                        # #     print([str(j)], cell_obj.value, end="\t")

            #vls = re.sub(r", $", "", vls)
            #print(vls)
            # sql = sql_pre + vls
            # print(sql)
            # # executing the sql statement
            # cursor.execute(sql)

            # # iterating over the rows and
            # # getting value from each cell in row
            # for row in worksheet.iter_rows():
            #     row_data = list()                
            #     for cell in row:                    
            #         row_data.append(str(cell.value))
            #         excel_data.append(row_data)

            # #print(excel_data)
            # #print(excel_data[:])
            # context2 = {"excel_data": excel_data}
            # context.update(context2)

            #return render (request, 'file_upload1/meta_upload4.html', context)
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
            smtpserver.login('support-ibia@ibdc.rcb.res.in', 'ibia@2024#') 
                    # print("email") 
            username = SimpleLazyObject(request.user)
            email_to=request.user.email
                    # print(email_to)
            message = """From: IBDC Support <support-ibia@ibdc.rcb.res.in>
To: To Person <"""+email_to+""">
MIME-Version: 1.0
Content-type: text/html
Subject: IMDA Project accession:"""+projectaccession+"""

Dear User,
<br/>
<p>This is an automatically generated email.</p>
<p>We would like to inform you that Run submitted by you is successfully registered in Indian
Metabolome Data Archive and will be released as per release date defined by you while
submission. Kindly note the Accession Details of your submission:</p>

<p>IMDA Project accession: """+projectaccession+"""</p>
<p>Your FTP Details are as below:</p>
<p>HOSTNAME: 14.139.42.253</p>
<p>USERNAME: """+ftpusername+"""</p>
<p>Password: """+ftppassword+"""</p>

<p>For any further assistance kindly contact us at:support[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IMDA</p>
<p>Indian Biological Data Centre </p>

"""


                    # print(message)
            smtpserver.sendmail(email_from, email_to, message)
            smtpserver.close()
            print("mail send")

            messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Experiments Data.'+'Please refer to Experiment(s) for Study ID: '+"'"+str(study_id_final)+"'") #showing a success message
            
            return redirect('experiment_display')


            #form_processed.save()

    else:
        s_form=SampleForm()        
        #return render(request, 'file_upload1/meta_upload2.html', context)
        return render(request, 'file_upload1/meta_upload3_oct6_23.html', context)

    # if request.method=='POST':
    #     s_form=ExperimentForm(request.POST)
    #     #to prevent the overwritting of preexisting objects queryset is set as none()
    #     t_form=SlideFormSet(request.POST, prefix='SlideForms', queryset=Slide.objects.none()) 
    #     #e_form=ExperimentFormSet(request.POST, prefix='Experiment1Form', queryset=Treatment1.objects.none()) 
    #     # trait_form=TraitFormSet(request.POST, prefix='TraitForms', queryset=Trait.objects.none())
    #     # other_form=OtherFieldsForm(request.POST)
    #     #req to get rid of the form tag in formsets
       

    #     #need to write code to process each form in the trait and treatment formset
    #     if s_form.is_valid() and t_form.is_valid():
    #         session_dictionary={} #not in use currently can remove it
    #         form_processed=s_form.save(commit=False) #saving an instance of the form for post submission processing
            
    #         #other form consists of Study Form Fields)
    #         # form_processed.tolerant_check=other_form.cleaned_data['tolerant_check']
    #         # form_processed.susceptible_check=other_form.cleaned_data['susceptible_check']
    #         # form_processed.contributors=other_form.cleaned_data['contributors']
    #         #auto filling the other entries of the study model based on the other entries
    #         form_processed.user=request.user

    #         #saving the study form (need to do this before saving the treatment and trait objects)
    #         try: #incase the there is no Study object in the dataset (try won't be executed)
    #             new_pk=100000+Experiment.objects.count()+1
    #         except:
    #             new_pk=100000+1
    #         form_processed.experiment_id=f'HISTOE_{new_pk}'.replace(" ","_")
    #         form_processed.save()

    #         #treatment forms
    #         experiment_formset_instances=t_form.save(commit=False)
    #         for i in experiment_formset_instances:
    #             i.experiment=Experiment.objects.get(experiment_id=form_processed.experiment_id) #saving the FK
    #             i.save()

            
    #         # #trait form            
    #         # trait_formset_instances=trait_form.save(commit=False)
    #         # for i in trait_formset_instances:
    #         #     i.study=Study.objects.get(study_id=form_processed.study_id) #saving the FK
    #         #     i.save()

    #         """The for loop below is possibly not required. The 'traits' and 'tissues' lists are no longer being used
    #         Remove and test if the meta_form works fine.
    #         """
    #         # for form in trait_form:
    #         #     traits.append(str(form.instance.trait_id.variable_name)) #for some reason I need to add 'instance' for referring to related fields in formsets
    #         #     #print(traits)
    #         #     tissues.append(str(form.instance.tissue.tissue_name))
    #         #     print(tissues)

    #         #The commented code below for storing session variables which I used for the first draft of generate_template, you can remove it since it is no longer being used
    #         # #set session valriables (will be passed to another view to generate csv)
    #         # session_dictionary={'study_id':form_processed.study_id,
    #         #                     'meta_trait':str(form_processed.meta_trait),
    #         #                     'max_bio':technical_replicatesssion
    #         #                     accession_list=accession_list['session_dictionary']=session_dictionary
            
    #         messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the Experiment Data.'+'The Unique Experiment Id is : '+"'"+str(form_processed.experiment_id)+"'") #showing a success message
    #         return redirect('dashboard') #url of the Step2 generate CSV template 
    # else:
    #     s_form=ExperimentForm()
    #     t_form=SlideFormSet(prefix='SlideForms', queryset=Slide.objects.none())
    #     #e_form=ExperimentFormSet(prefix='Experiment1Form', queryset=Treatment1.objects.none())
        
    #     # trait_form=TraitFormSet(prefix='TraitForms', queryset=Trait.objects.none())
    #     # other_form=OtherFieldsForm
    # return render (request, 'file_upload1/meta_upload3.html', {'experiment_form':s_form,'slide_form':t_form,
    #                                                         'slide_helper':slide_helper,
    #                                                         })

#@login_required
@csrf_exempt
def meta_form4(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = SampleForm()
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title')
    sample_fields_arr  = samples_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID')
    samples_common_fields_arr = samples_common_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Sample_ID_Display', 'Sample_Identifier', 'Taxon_ID', 'Organism_Name', 'Source_Organ', 'Laterality', 'Source_Tissue', 'Source_Cell', 'Number_of_Images', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status').filter(user_id=userid)
    context = {'db_data': stud_arr, 'sample_fields': sample_fields_arr, 'samples_data_browse': samples_common_fields_arr} 
    return render (request, 'file_upload1/meta_upload4.html', context)


#@login_required
@csrf_exempt
def meta_form5(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = ExperimentFormFinal()
    stud_arr  = Study.objects.all().values('project_id', 'study_id', 'Imaging_Type_ID', 'title')
    exp_fields_arr  = experiments_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID')
    exp_common_fields_arr = experiments_common_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID_Display', 'images_fnm_path', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_manufacturer', 'instrument_model', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status').filter(user_id=userid)
    context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr, 'exp_data_browse': exp_common_fields_arr} 
    return render (request, 'file_upload1/meta_upload5.html', context)


@login_required
@csrf_exempt
def run_upload(request):
    context={}
    userid=str(request.user.pk)
    print(userid)
    s_form = ExperimentFormFinal()
    user_id=str(request.user.pk)
    users_ftp_arr  = Profile.objects.filter(user_id=user_id).values('id','ftp_username', 'ftp_password')
    #exp_fields_arr  = experiments_master.objects.all().values('Field_ID', 'Form_Element_ID', 'Field_Name', 'Information_Level', 'Mandatory_Status', 'Imaging_Type_ID')
    #exp_common_fields_arr = experiments_common_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID_Display', 'images_fnm_path', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_manufacturer', 'instrument_model', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status')
    #context = {'db_data': stud_arr, 'exp_fields': exp_fields_arr, 'exp_data_browse': exp_common_fields_arr} 
    context = {'db_data': users_ftp_arr} 
    return render (request, 'file_upload1/run_upload.html', context)

#@login_required
def observation_upload(request):
    userid=str(request.user.pk)
    print(userid)
    """
    The function below processes the data so that it can later be stored in the Observation Model
    The entire function can be moved to utils.py and imported here so that the code is cleaner
    """
    # def process_data(data):
    #     #creating a empty dataframe to store the processed values, this corresponds to the columns of the Observation Model
    #     data_processed=pd.DataFrame(columns=['Accession no','Variable','Biological Rep','Technical Rep','Value'])
        
    #     #regex to identify and store the columns with values (bio + tech reps)
    #     reps=data.filter(regex='b\d').columns
    #     reps=[i.split('_') for i in list(reps)]
    #     """
    #     the biological_reps and techincal reps store the exact values of biological and technical replicates (no duplicates)
    #     small lambda func used in sorted() below is to ensure that the order of the values is correct
    #     this ensures that the list is ['b1', 'b2', 'b3'] and not ['b3','b1','b2'], basically it maintains an order
    #     if the input is 2 biological and 3 technical replicates then the 2 variables below will have the value -
    #     ['b1','b2'] and ['t1','t2','t3']
    #     """
    #     biological_reps=sorted(list(set([i[0] for i in reps])), key=lambda key:int([i for i in re.split('([0-9]+)', key)][1]))
    #     technical_reps=sorted(list(set([i[1] for i in reps])), key=lambda key:int([i for i in re.split('([0-9]+)', key)][1]))
        
    #     #finding the unique accessions and variables
    #     accessions=data['accession'].unique()
    #     variables=data['trait_name'].unique() #only one variable will be passed here (so it's already unique)
        
    #     #storing the count of the unique elements of each col
    #     len_accessions=len(accessions)
    #     len_biological_reps=len(biological_reps)
    #     len_technical_reps=len(technical_reps)
    #     #rows=len_accessions*len_biological_reps*len_technical_reps
        
    #     #create individual lists for each of the columns and then fit them into the created dataframe (the order of the created lists is very important)
    #     technical_rep_list=np.tile(technical_reps,(len_accessions*len_biological_reps))
    #     biological_rep_list=np.tile(np.repeat(biological_reps,len(technical_reps)),(len_accessions))
    #     variables_list=np.repeat(variables,(len_accessions*len_biological_reps*len_technical_reps))
    #     accessions_list=np.repeat(accessions,(len_biological_reps*len_technical_reps))
    #     #storing the values as a list too, do a manual check every time you change any code related to Observation Model
    #     #it's esentially creating a transpose of each of the values row and then appending it to an array i.e. then used to create a df
    #     values_list=np.array([])
    #     for i in range(0,data.shape[0]):
    #         values_list=np.append(values_list,data.filter(regex='b\d').iloc[i])
        
    #     #filling the columns of the final df
    #     data_processed['Accession no']=accessions_list
    #     data_processed['Variable']=variables_list
    #     data_processed['Biological Rep']=biological_rep_list
    #     data_processed['Technical Rep']=technical_rep_list
    #     data_processed['Value']=values_list
        
    #     return(data_processed)
    
    if request.method=='POST':
        #form takes an additional arg of user to limit the choices to the ones which have been uploaded by the user
        obs_form=ObservationForm(request.user,request.POST, request.FILES)
        if obs_form.is_valid():
            try:
                uploaded_file=request.FILES['web_document']
                file_ext=uploaded_file.name.split('.')[-1] #to get the file extension, if it's not csv it will not allow upload
                if file_ext=='csv':
                    file=uploaded_file.read().decode('utf-8') #reads from inmemoryupload
                    reader=csv.DictReader(io.StringIO(file))
                    data = [line for line in reader]
                    uploaded_file=pd.DataFrame(data) #storing the uploaded file as a df
                    #checking for null values and storing them as np.nan
                    value_columns=uploaded_file.filter(regex='b\d').columns
                    replace_values={'na':np.nan,'-':np.nan,'NA':np.nan}
                    uploaded_file[value_columns]=uploaded_file[value_columns].replace(replace_values)

                    #creating a list of dfs, one for each trait_name which have been processed
                    #the reason for doing this is because the function 'process_data' is currently capable of handling data a single trait at a time
                    #list_df=[process_data(uploaded_file[uploaded_file['trait_name']==i]) for i in uploaded_file['trait_name'].unique()]

                    #the final df which will be saved to the model
                    #processed_df=pd.concat(list_df) #concatenating all of the processed data into a single df
                    #processed_df=processed_df.reset_index(drop=True)
                    #uploaded_file=process_data(uploaded_file)
                    # print(type(processed_df), processed_df.columns) #the uploaded file is the modified csv file

                    # print(processed_df.shape)
                    obs_form_instance=obs_form.save(commit=False)

                    # print(obs_form_instance.project)

                    #creating instances of the Observation model using our parsed df
                    obs_instances=[Observation(experiment=obs_form_instance.experiment,
                                    image_name=obs_form_instance.image_name,
                                    web_document=obs_form_instance.web_document,
                                   )]
                    #creating the Observation model from the above instances
                    #keep in mind that bulk_create has certain limitations like it does not call the save() func
                    Observation.objects.bulk_create(obs_instances)
                    messages.add_message(request, messages.SUCCESS, 'Successfully Uploaded the data') #display a success message after successful submission
                    return redirect('dashboard') #redirects to this page after success

                else:
                    #can make this message more robust, basically tell the user why his file was not uploaded
                    #eg -maybe the file was not a csv or there was a non-numeric value in the values list, etc.
                    messages.add_message(request, messages.WARNING, 'Unable to upload the data, please check if the data has been uploaded in the correct format')
                    
            except:
                messages.add_message(request, messages.INFO, 'Unable to upload the data, please check if the format of the csv file is correct')


    else:
        obs_form=ObservationForm(request.user)
        #messages.add_message(request,messages.ERROR, 'Unable to upload the data')
    
    return render(request, 'file_upload1/observation_upload.html', {'observation_form':obs_form})

#new view for doing the template generation
#@login_required
def observation_template_generate(request):
    userid=str(request.user.pk)
    print(userid)
    if request.method=='POST':
        template_form=TemplateForm(request.POST)
        template_form.fields['project'].queryset=Project.objects.filter(user=request.user) #to show the studies i.e. only uploaded by the user

        if template_form.is_valid():
            project_id=template_form.cleaned_data['project']
            accession_list=[i.replace("\r","") for i in template_form.cleaned_data['accession_list'].split("\n")] #to store the accessions as a list 
            biological_replicates=template_form.cleaned_data['biological_replicates']
            technical_replicates=template_form.cleaned_data['technical_replicates']
            try:
                project_id=str(project_id)
                #UDSC_2021_rice bacterial blight disease resistance
                project_obj=Project.objects.filter(project_id=project_id).values() #can change the .filter to .get since the project_id is unique
                meta_trait=MetaTrait.objects.filter(pk=project_obj[0]['meta_trait_id']).values()[0]['name'] #getting name of the metatrait
                accession_list=accession_list
                biological_replicates=biological_replicates
                technical_replicates=technical_replicates
                
                #uses the project id to get the related trait queryset and get the required id (trait_id/variable_id or tissue_id) which will be used to get a queryset of the req model (Variable or Tissue)
                #have added an order_by('id') method after calling the trait list so that the order of the called objects is the same

                trait_list=Trait.objects.filter(project_id=project_obj[0]['id']).order_by('trait_id') #list of trait objects sorted by trait id
                trait_names=list(Variable.objects.filter(id__in=trait_list.values_list('trait_id')).values_list('variable_name',flat=True))
                tissues=[i.tissue.tissue_name for i in trait_list] #recovering the name of the tissue for each trait (can be the same for different traits)
                
                #getting the treatment queryset and then appending all of the treatment names and the treatment values (as separate vars)
                treatment_list=Treatment.objects.filter(project=project_obj[0]['id'])
                first_name="+".join([i.first_name for i in treatment_list])
                last_name="+".join([i.last_name for i in treatment_list])
                
                response=HttpResponse(content_type='text/csv')

                filename='attachement; filename='+project_id+"_"+date.today().strftime("%d_%m_%Y")+".csv" #setting the name of the file as the project_id followed by the current date
                response['Content-Disposition']=filename
                
                final_df=generate_csv(project_id,meta_trait,biological_replicates,technical_replicates,
                                trait_names,tissues, accession_list, first_name,last_name)
                final_df.to_csv(index=False,path_or_buf=response)
                return response

            except:
                return HttpResponse('Unable to generate template CSV please report to site admin')

            # return redirect('obs_csv',project_id,accession_list,biological_replicates,technical_replicates)
    else:
        template_form=TemplateForm()
        template_form.fields['project'].queryset=Project.objects.filter(user=request.user)
    
    return render(request, 'file_upload1/observation_template_generate.html', {'template_form':template_form})


def render_to_pdf(template_src, project):
    """
    Function to generate a pdf template, this can be moved to utils.py
    """
    template = get_template(template_src)
    html  = template.render(project)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-16")), result)
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return None

#Opens up page as PDF
class ViewProjectPDF(LoginRequiredMixin,View):	
    def get(self, request, *args, **kwargs):
        #have to pass the context object as a dictionary to the template
        project={'project':Project.objects.get(pk=self.kwargs['pk'])}
        pdf = render_to_pdf('file_upload1/project_view_pdf.html',project)
        return HttpResponse(pdf, content_type='application/pdf')

#a CBV to view the unique files uploaded to the Observation Model
# class ObservationFilesView(LoginRequiredMixin, View):
#     model=Observation
#     template_name="file_upload/observation_view.html"

#     def get(self,request, *args, **kwargs):
#         observations=Observation.objects.filter(project=self.kwargs['pk']).order_by(
#             'observation_document').values('observation_document').distinct()
#         return render(request, 'file_upload/observation_view.html', {"observations":observations})

#@login_required #only logged in users can download stuff (can add user level permissions here, if required)
def DownloadObservationFile(request, filename):
    filepath = os.path.join(settings.MEDIA_ROOT,filename)
    return sendfile(request, filepath, mimetype='application/force-download')

#@login_required #only logged in users can download stuff (can add user level permissions here, if required)
def DownloadManual(request):
    filepath = os.path.join(settings.MEDIA_ROOT,"RPDB-manual-V-1.0.pdf")
    return sendfile(request, filepath, mimetype='application/pdf')

#View for showing the uploaded data as a ListView, currently not in use (Observation model)
# class ObservationListView(LoginRequiredMixin,ListView):
#     template_name="file_upload/observation_list_view.html"
#     model=Observation
#     paginate_by = 50
#     def get_queryset(self,**kwargs):
#         observation_list=Observation.objects.filter(observation_document=self.kwargs['filename'],
#             project__user=self.request.user.id)
#         return observation_list

# Detail, Create, Update and DeleteViews here
class ProjectView(LoginRequiredMixin, DetailView):
    template_name="file_upload1/project_view.html"
    model=Project

    def get_queryset(self, **kwargs):
        return Project.objects.filter(pk=self.kwargs['pk'],user_id=self.request.user.id)
    
class StudyView(LoginRequiredMixin, DetailView):
    template_name="file_upload1/study_view.html"
    model=Study

    def get_queryset(self, **kwargs):
        return Study.objects.filter(pk=self.kwargs['pk'],user_id=self.request.user.id)
    
    # def test_func(self):
    #     return self.request.user.id 
# class MethodListView(LoginRequiredMixin, ListView):
#     template_name='file_upload/method_list_view.html'
#     model=Method

#     def get_queryset(self):
#         query=self.request.GET.get('mname') #a get request which helps in filtering the ListView based on the user input

#         if query:
#             method_list = self.model.objects.filter(Q(method_name__icontains=query
#             ) | Q(method_description__icontains=query)).order_by('method_name')
#         else:
#             method_list=self.model.objects.all().order_by('method_name')
#         return method_list

# class DevelopmentalStageListView(LoginRequiredMixin, ListView):
#     template_name='file_upload/developmental_stage_list_view.html'
#     model=GrowthStage

#     def get_queryset(self):
#         query=self.request.GET.get('mname') #a get request which helps in filtering the ListView based on the user input

#         if query:
#             growthstage_list = self.model.objects.filter(Q(growth_stage_description__icontains=query
#             ) | Q(growth_stage_name__icontains=query)).order_by('growth_stage_name')
#         else:
#             growthstage_list=self.model.objects.all().order_by('growth_stage_name')
#         return growthstage_list

# class MetaTraitListView(LoginRequiredMixin, ListView):
#     template_name='file_upload/meta_trait_list_view.html'
#     model=MetaTrait

#     def get_queryset(self):
#         query=self.request.GET.get('mname') #a get request which helps in filtering the ListView based on the user input

#         if query:
#             metatrait_list = self.model.objects.filter(Q(name__icontains=query
#             ) | Q(description__icontains=query)).order_by('name')
#         else:
#             metatrait_list=self.model.objects.all().order_by('name')
#         return metatrait_list

# class TraitListView(LoginRequiredMixin, ListView):
#     template_name='file_upload/trait_list_view.html'
#     model=Variable

#     def get_queryset(self):
#         query=self.request.GET.get('mname') #a get request which helps in filtering the ListView based on the user input

#         if query:
#             variable_list = self.model.objects.filter(Q(variable_name__icontains=query
#             ) | Q(variable_description__icontains=query)).order_by('variable_name')
#         else:
#             variable_list=self.model.objects.all().order_by('variable_name')
#         return variable_list

# class TissueListView(LoginRequiredMixin, ListView):
#     template_name='file_upload/tissue_list_view.html'
#     model=Tissue

#     def get_queryset(self):
#         query=self.request.GET.get('mname') #a get request which helps in filtering the ListView based on the user input

#         if query:
#             tissue_list = self.model.objects.filter(Q(tissue_name__icontains=query
#             ) | Q(tissue_description__icontains=query)).order_by('tissue_name')
#         else:
#             tissue_list=self.model.objects.all().order_by('tissue_name')
#         return tissue_list


# #CreateViews for all ontologies
# class MethodCreateView(LoginRequiredMixin,CreateView):
#     template_name='file_upload/create_method.html'
#     model=Method
#     fields=['method_name','method_class','method_description','method_ref',
#         'scale_id','scale_name','scale_class','scale_ref','category1','category13']

#     def form_valid(self, form): #to set uploaded_by to user (we can set the method to self.request.user even when the field is excluded from the form)
#         form.instance.method_user = self.request.user
#         return super(MethodCreateView, self).form_valid(form)

# class GrowthStageCreateView(LoginRequiredMixin,CreateView):
#     template_name='file_upload/create_growthstage.html'
#     model=GrowthStage
#     fields=['growth_stage_name','growth_stage_description']

#     def form_valid(self, form): #to set uploaded_by to user
#         form.instance.growth_stage_user = self.request.user
#         return super(GrowthStageCreateView, self).form_valid(form)

# class MetaTraitCreateView(LoginRequiredMixin,CreateView):
#     template_name='file_upload/create_metatrait.html'
#     model=MetaTrait
#     fields=['name','description']

#     def form_valid(self, form): #to set uploaded_by to user
#         form.instance.meta_trait_user = self.request.user
#         return super(MetaTraitCreateView, self).form_valid(form)

# class VariableCreateView(LoginRequiredMixin,CreateView):
#     template_name='file_upload/create_variable.html'
#     model=Variable
#     fields=['variable_name','variable_description']

#     def form_valid(self, form): #to set uploaded_by to user
#         form.instance.variable_user = self.request.user
#         return super(VariableCreateView, self).form_valid(form)

# class TissueCreateView(LoginRequiredMixin,CreateView):
#     template_name='file_upload/create_tissue.html'
#     model=Tissue
#     fields=['tissue_name','tissue_description']

#     def form_valid(self, form): #to set uploaded_by to user
#         form.instance.tissue_user = self.request.user
#         return super(TissueCreateView, self).form_valid(form)

# #CreateViews for all ontologies
# class MethodUpdateView(LoginRequiredMixin,UpdateView):
#     template_name='file_upload/update_method.html'
#     model=Method
#     fields=['method_name','method_class','method_description','method_ref',
#         'scale_id','scale_name','scale_class','scale_ref','category1','category13']

# @login_required
# def visualization(request): #made a basic view to test out how plotly works
#     np.random.seed(1)
#     x = np.random.randn(500)
#     graphs = []
#     fig =make_subplots(rows=3, cols=1,subplot_titles=[
#         'Plot1', 
#         'TPR vs FPR', 
#         'Precision vs Recall'
#     ],)

#     trace=go.Histogram(y=x)

#     fig.append_trace(trace,1,1)
#     fig.append_trace(trace,2,1)
#     fig.append_trace(trace,3,1)

#     fig.update_layout(
#         title='Checking Something Here',
#         height=1000,
#         width= 1000)

#     # Getting HTML needed to render the plot.
#     plot_div = plot({'data':fig}, output_type='div')

#     return render (request, 'file_upload/demo.html', context={'plot_div':plot_div})



    
