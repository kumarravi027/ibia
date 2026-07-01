from django.shortcuts import render, redirect
from django.views.generic import ListView
from django.views import View
from file_upload1.models import Project, Study, Collaborators, samples_common_fields, experiments_common_fields, research_domain, data_access_request, experiments_distinct_fields, samples_distinct_fields, samples_master, imaging_types, experiments_master,Visit,DownloadCount,share_data,ActiveURl_IP_Perday,StudyViewsCount,Feedback
from file_upload1.views import study_details,data_access_request
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
import os
import zipfile
from django.conf import settings
# Create your views here.
from django.http import HttpResponse
from users.models import Profile, Organization, Country,State
from django.db.models import Count
import json
from django.db.models import Sum, IntegerField, F, Value ### Stats
from django.db.models.functions import Cast, Coalesce, NullIf ### Stats
from django.http.response import JsonResponse
from django.utils import timezone
from django.contrib import messages
from django.db import transaction, IntegrityError, DatabaseError, connections ## for second database connection
from django.core.exceptions import ObjectDoesNotExist
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.http import HttpResponseForbidden

from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils.http import urlsafe_base64_decode

from django.http import HttpResponseBadRequest
from django.db.models import Q

from django.views.generic import TemplateView
from django.db import connections
from django.contrib.auth.mixins import LoginRequiredMixin

import subprocess

import PIL
from PIL import Image

import cv2

from datetime import datetime

##### Histopathology Images Viewer Library

import requests

import openslide
from openslide import open_slide
from openslide.deepzoom import DeepZoomGenerator
Image.MAX_IMAGE_PIXELS = None
import matplotlib.pyplot as plt
import numpy as np

from io import StringIO

from pathlib import Path
import pydicom

from pydicom.uid import ImplicitVRLittleEndian
from openpyxl import Workbook
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
import io

from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent

# Create your views here.
from django.http import HttpResponse

# To convert html template into PDF
from weasyprint import HTML
from django.utils.timezone import now


from collections import OrderedDict

# second database connection


# def index(request):
#     return render(request, 'home.html')

def about(request):
    return render(request, 'about.html')

def manual(request):
    return render(request, 'manual.html')

def collaborators(request):
    return render(request, 'collaborators.html')

def contact(request):
    return render(request, 'contact.html')

def datapolicy(request):
    return render(request, 'datapolicy.html')

def help(request):
    return render(request, 'help.html')

def faqs(request):
    return render(request, 'faqs.html')

def caib(request):
    return render(request, 'caib.html')

# @method_decorator(cache_page(60*60), name='dispatch') # Caching
#class dashboard(LoginRequiredMixin, View):    

## Function to convert tiff/tif images to jpg format
def convert_tiff_to_jpg(original_file_with_path, converted_file_with_path):### AS: 13/02/2025
    if os.path.exists(converted_file_with_path):
        return f"{converted_file_with_path}"
    else:
        with Image.open(original_file_with_path) as img:
            # Resize the image (e.g., 800x800)
            new_size = (800, 800)
            img_resized = img.resize(new_size)  # Use Antialias for high-quality resizing

            # Save the resized image as JPG
            img_resized.convert('RGB').save(converted_file_with_path, 'JPEG')

class dashboard(View):  
    def get(self,request):
        context={}
        userid=str(request.user.pk)
        print(userid)
        group_id = request.user.profile.group_id
        print(group_id)

        if group_id == 2:
            return redirect('review_decision')
        elif group_id == 3:
            return redirect('sampleMaster_list')
        elif request.user.is_superuser:
            return redirect('super_user')

        proj_cnt  = Project.objects.filter(user_id=userid, db_status='D').count()
        stdy_cnt  = Study.objects.filter(user_id=userid, db_status='D').count()
        samples_cnt  = samples_distinct_fields.objects.filter(user_id=userid, db_status='D').count()
        exp_cnt  = experiments_distinct_fields.objects.filter(user_id=userid, db_status='D').count()

        proj_id_stdy_id  = Study.objects.all().values('study_id','project_id','title','submitter_status').filter(user_id=userid, db_status='D').distinct().order_by('study_id')
        proj_id_dis  = Project.objects.all().values('id','project_id').filter(user_id=userid, db_status='D').distinct()

        proj_pk_id_dis = {}
        proj_stud_arr = {}

        for pidd in proj_id_dis:
            idp = pidd['id']
            idsp = pidd['project_id']
            proj_pk_id_dis[idp] = idsp
            #print(proj_pk_id_dis[idp])

        study_titl_arr = {}
        study_submit_stat_arr = {}

        for proj_stud in proj_id_stdy_id:
            pid = proj_stud['project_id']
            sid = proj_stud['study_id']
            titl = proj_stud['title']
            submit_stat = proj_stud['submitter_status']
            if submit_stat == 'S':
                study_submit_stat_arr[sid] = submit_stat
            idsp = proj_pk_id_dis[pid]
            if idsp in proj_stud_arr:
                study_titl_arr[sid] = titl
                proj_stud_arr[idsp] = study_titl_arr
            else:
                study_titl_arr = {}
                study_titl_arr[sid] = titl
                proj_stud_arr[idsp] = study_titl_arr

            #print(idsp)
            #proj_stud_arr.setdefault(idsp, []).append(sid)
            #proj_stud_arr.setdefault(idsp, []).append(titl)

        #print(proj_stud_arr)

        rs_dmn_arr = dict()

        project_data_browse_arr  = Project.objects.all().values('id','project_id', 'Project_Title', 'Thumnail_Image', 'Description', 'publication', 'funder', 'grant_identifier', 'ethics_statement', 'any_other_information').filter(user_id=userid, db_status='D')
        research_domain_arr  = research_domain.objects.all().values('Research_Domain_ID', 'Research_Domain_Name')

        ''' Tiff to JPEG conversion Code

        tiff_dir = 'media/thumbnail/'
        jpeg_dir = 'media/thumbnail/jpg/'
        # Loop through all the files in the TIFF directory
        for filename in os.listdir(tiff_dir):
            if filename.endswith('.tif') or filename.endswith('.tiff'):
                #print(tiff_dir + filename)
                img_path = tiff_dir+filename
                #print(img_path)
                read = cv2.imread(img_path)
                outfile = filename.split('.')[0] + '.jpg'
                print(outfile)
                outfile_path = jpeg_dir+outfile
                cv2.imwrite(outfile_path,read,[int(cv2.IMWRITE_JPEG_QUALITY), 100])
        '''

        context = {'project_count': proj_cnt, 'study_count': stdy_cnt, 'samples_count': samples_cnt, 'exp_count': exp_cnt, 'rs_dmn_arr': rs_dmn_arr, 'sample_fields': research_domain_arr, 'project_data_browse': project_data_browse_arr, 'proj_stud_arr': proj_stud_arr, 'study_submit_stat_arr': study_submit_stat_arr}
        
        return render(request, 'dashboard.html', context)
    
class caib_dashboard(View):  
    def get(self,request):
        context={}
        userid=str(request.user.pk)
        print(userid)
        group_id = request.user.profile.group_id
        print(group_id)

        if group_id == 2:
            return redirect('review_decision')
        elif group_id == 3:
            return redirect('sampleMaster_list')
        elif request.user.is_superuser:
            return redirect('super_user')

        #distinct_groups = basline_patient_info.objects.values_list('project', flat=True).distinct()
        with connections['second_db'].cursor() as cursor:
            cursor.execute("SELECT * from projects where abbrevation IN (select distinct(project) FROM basline_patient_info)")
            basline_patient_info_rows = cursor.fetchall()
            
        with connections['second_db'].cursor() as cursor:
            cursor.execute("SELECT b.patientidentifier, b.patient_gender, o.organization_name, o.location, b.marital_status, pct.project_name, b.subcohort, pcd.clinical_stageseven, pcd.tumorepicentre, b.state, b.country   FROM basline_patient_info b LEFT JOIN organizations o ON b.organization = o.organization_name LEFT JOIN patient_clinical_course_details pcd ON b.id = pcd.patient_id LEFT JOIN projects pct ON b.project = pct.abbrevation order by b.id ASC limit 500")
            complete_basline_patient_info_rows = cursor.fetchall()
            
        for row in basline_patient_info_rows:
            print(row[1])

        context = {'row_arr': basline_patient_info_rows, 'complete_patient_details_arr': complete_basline_patient_info_rows}
        #context = {'project_count': proj_cnt, 'study_count': stdy_cnt, 'samples_count': samples_cnt, 'exp_count': exp_cnt, 'rs_dmn_arr': rs_dmn_arr, 'sample_fields': research_domain_arr, 'project_data_browse': project_data_browse_arr, 'proj_stud_arr': proj_stud_arr, 'study_submit_stat_arr': study_submit_stat_arr}
        
        return render(request, 'caib_dashboard.html', context)
    
    # intro/views.py



class CaibView(LoginRequiredMixin, TemplateView):
    template_name = "file_upload1/caib_project_view.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        patient_identifier = self.kwargs['pk']

        # =====================================
        # Patient Summary + Internal Patient ID
        # =====================================
        with connections['second_db'].cursor() as cursor:

            cursor.execute("""
                SELECT
                    b.id,
                    b.patientidentifier,
                    b.patient_gender,
                    o.id,
                    o.organization_name,
                    o.location,
                    b.project,
                    b.marital_status,
                    b.subcohort,
                    pcd.clinical_stageseven,
                    pcd.tumorepicentre,
                    b.state,
                    b.country
                FROM basline_patient_info b
                LEFT JOIN organizations o
                    ON b.organization = o.organization_name
                LEFT JOIN patient_clinical_course_details pcd
                    ON b.id = pcd.patient_id
                WHERE b.patientidentifier = %s
                LIMIT 1
            """, [patient_identifier])

            patient_row = cursor.fetchone()

        if not patient_row:
            context["patient"] = None
            context["category_data"] = []
            return context

        patient_db_id = patient_row[0]
        context["patient"] = patient_row

        # =====================================
        # Metadata Mapping
        # =====================================
        with connections['second_db'].cursor() as cursor:

            cursor.execute("""
                SELECT
                    variable_group,
                    variable,
                    mysql_table_name,
                    mysql_field_name,
                    category_order,
                    t_head_order
                FROM patient_info
                ORDER BY
                    category_order,
                    t_head_order,
                    id
            """)

            metadata_rows = cursor.fetchall()

        category_data = OrderedDict()

        # =====================================
        # Dynamic Data Fetch
        # =====================================
        for row in metadata_rows:

            variable_group = row[0]
            variable = row[1]
            table_name = row[2]
            field_name = row[3]
            category_order = row[4]
            t_head_order = row[5]

            value = None

            if table_name and field_name:

                try:

                    table_name = table_name.lower()

                    with connections['second_db'].cursor() as cursor:

                        # Master Table
                        if table_name == "basline_patient_info":

                            query = f"""
                                SELECT {field_name}
                                FROM basline_patient_info
                                WHERE id = %s
                                LIMIT 1
                            """

                            cursor.execute(query, [patient_db_id])

                        # Child Tables
                        else:

                            query = f"""
                                SELECT {field_name}
                                FROM {table_name}
                                WHERE patient_id = %s
                                LIMIT 1
                            """

                            cursor.execute(query, [patient_db_id])

                        result = cursor.fetchone()

                        if result:
                            value = result[0]

                except Exception as e:

                    print(
                        f"ERROR => "
                        f"{table_name}.{field_name}: {e}"
                    )

            # =====================================
            # Skip Empty Values
            # =====================================
            if (
                value is None
                or str(value).strip() == ""
                or str(value).strip().upper() in ["NA", "N/A", "NULL"]
            ):
                continue

            # =====================================
            # Create Category
            # =====================================
            if variable_group not in category_data:

                category_data[variable_group] = {
                    "category_order": category_order,
                    "fields": []
                }

            category_data[variable_group]["fields"].append({
                "variable": variable,
                "value": value,
                "t_head_order": t_head_order
            })

        # =====================================
        # Remove Empty Categories
        # =====================================
        category_data = {
            k: v
            for k, v in category_data.items()
            if len(v["fields"]) > 0
        }

        # =====================================
        # Sort Categories
        # =====================================
        sorted_categories = sorted(
            category_data.items(),
            key=lambda x: x[1]["category_order"]
        )

        context["category_data"] = sorted_categories

        return context

'''
        tiff_dir = 'media/thumbnail'

        jpeg_dir = 'media/thumbnail/jpg'

        # Loop through all the files in the TIFF directory
        for filename in os.listdir(tiff_dir):
            #if filename.endswith('.tif') or filename.endswith('.tiff'):
            if filename.endswith('.png'):
                # Open the multi-TIFF file
                im = Image.open(os.path.join(tiff_dir, filename))

                # Save each frame of the multi-TIFF as a separate JPEG file
                for i in range(im.n_frames):
                    im.seek(i)
                    # Set the filename of the JPEG file
                    jpeg_filename = os.path.splitext(filename)[0] + f'_frame{i}.jpg'
                    print(jpeg_filename)
                    # Save the current frame as a JPEG file
                    if im.mode == 'RGBA':
                        im = im.convert('RGB')
                    im.save(os.path.join(jpeg_dir, jpeg_filename))

        ##### Research Domain ID, Name Array #########
        for res_dom in research_domain_arr:
            dmn_id = res_dom['Research_Domain_ID']
            dmn_nm = res_dom['Research_Domain_Name']
            rs_dmn_arr[dmn_id] = dmn_nm        
'''

    # def test_func(self): use with UserPassesTestMixin for handling auth, if you want to restrict access to certain users
    #     pass
class index(View):  
    def get(self,request):
        context={}
        userid=str(request.user.pk)
        #print(userid)
        #print (proj_cnt.count())
        stdy_cnt  = Study.objects.all().values('study_id').filter(db_status='D',reviewer_status='A',submitter_status='S')
        stdy_cnt_with_pid  = Study.objects.all().values('project_id').filter(db_status='D',reviewer_status='A',submitter_status='S')
        proj_cnt  = Project.objects.all().values().filter(db_status='D',id__in=stdy_cnt_with_pid)
        #samples_cnt  = samples_distinct_fields.objects.all().values().filter(db_status='D',Study_ID__in=stdy_cnt)
        samples_cnt  = samples_common_fields.objects.all().values().filter(db_status='D',Study_ID__in=stdy_cnt)
        #exp_cnt  = experiments_distinct_fields.objects.all().values().filter(db_status='D',Study_ID__in=stdy_cnt)
        result = Study.objects.aggregate(total_images=Sum(Cast(NullIf(F('no_images'), Value('')), IntegerField())))
        exp_cnt = result['total_images'] or 0

        ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')

        # Check if the IP address is already recorded
        visit, created = Visit.objects.get_or_create(ip_address=ip_address)

        if not created:
            # If the entry already exists, increment the visit count
            visit.count += 1
            visit.save()  # Save the updated count
        else:
            # If it was created, the count starts at 0 and we can keep it as is
            visit.count = 1  # Initialize to 1 for the new visit
            visit.save()  # Save the new entry

        total_count = Visit.objects.exclude(ip_address__in=['10.74.0.1','172.30.0.81','10.74.0.108']).aggregate(total_count=Sum('count'))['total_count']#### AS updated Dec 01, 2025
        if total_count is None:
            total_count = 0

        # Fetch user counts with state code and state ID
        user_counts = (
            Profile.objects
            .values('state__statecode', 'state_id')  # Include state_id in the values
            .annotate(
                registration_count=Count('user')  # Count of registrations related to the user
            )
        )
    
        # Fetch all states
        states = State.objects.all()
    
        # Create a dictionary to store state information
        state_info = {
            state.statecode: {
                'color': state.color,
                'latitude': state.latitude,
                'longitude': state.longitude,
                'title': state.statename
            }
            for state in states
        }
    
        # Prepare JSON data for AMCharts
        data = []
    
        for user_count in user_counts:
            state_code = user_count['state__statecode']
            registration_count = user_count['registration_count']
            state_id = user_count['state_id']  # Get the state ID
    
            # Skip states that are not available
            if state_code == "NA":
                continue
            
            # Get state information from the dictionary
            state_data = state_info.get(state_code, {})
            color = state_data.get('color', '#FFFFFF')
            latitude = state_data.get('latitude', '0')
            longitude = state_data.get('longitude', '0')
            title = state_data.get('title', '')
    
            data.append({
                'id': state_code,  # This should match AMCharts state ID format
                'value': registration_count,  # Registration count
                'color': color,
                'latitude': latitude,
                'longitude': longitude,
                'title': title,
                'state_id': state_id  # Include the state ID
            })
    
        
        # Convert the data to JSON
        json_datatt = json.dumps(data)
        # print(json_datatt)
        
        context = {'project_count': proj_cnt, 'study_count': stdy_cnt, 'samples_count': samples_cnt, 'exp_count': exp_cnt,
                   'json_datatt':json_datatt,'total_count':total_count}
        return render(request, 'home.html', context)

class browsedata_card(View):
    def get(self,request):
        template_name='studybrowse_card.html'

        observation_list = Study.objects.values(
    'project__id',
    'project__project_id',
    'project__Project_Title',
    'project__Description',
    'project__Thumnail_Image',
    'project__publication',
    'study_id',
    'no_images',
    'images_dir_size',
    'title',
    'summary',
    'licence_type',
    'release_date',
    'id',  # Assuming 'id' is the primary key field of the Study model
    'user__profile__organization__name',
    'user__profile__ftp_username'
).filter(db_status='D', submitter_status='S', reviewer_status='A').distinct().order_by('id')

        ########################################################
        ######### To display Study-wise downloads count ########
        ########################################################

        downloads_summary = DownloadCount.objects.values('study').annotate(total_downloads=Sum('download_count'))

        # Convert to dictionary
        sdty_id_download_cnt = {item['study']: item['total_downloads'] or 0 for item in downloads_summary}

        print(sdty_id_download_cnt)
        print()

        ########################################################
        ######### To display Study-wise views count ########
        ########################################################

        views_summary = StudyViewsCount.objects.values('study').annotate(total_downloads=Sum('view_count'))

        # Convert to dictionary
        sdty_id_views_cnt = {item['study']: item['total_downloads'] or 0 for item in views_summary}

        print(sdty_id_views_cnt)
        print()

        ########################################################
        ######### To display Study-wise number of images ########
        ########################################################

        img_numb_arr = experiments_distinct_fields.objects.filter(image_validation_status='Ok', db_status='D').values('Study_ID').annotate(sample_count=Count('Sample_Identifier'))

        #print(img_numb_arr)
        # Convert to dictionary: { Study_ID: sample_count }

        img_numb_dict = {item['Study_ID']: item['sample_count'] for item in img_numb_arr}
        print(img_numb_dict)
        print()

        for rec in observation_list:
            data_path_arr = '/IBIA/'+rec['user__profile__ftp_username']+'/IBIA/'+rec['project__project_id']+'/'+rec['study_id']+'/'


        print(observation_list.query)



        counttotal=observation_list.count()
        # paginator = Paginator(observation_list, counttotal) # Show 25 contacts per page.
        # page_number = request.GET.get('page')
        # page_obj = paginator.get_page(page_number)

        return render(request, 'studybrowse_card.html', {
            'observation_list':observation_list,
            'counttotal':counttotal,
            'img_numb_dict': img_numb_dict,
            'sdty_id_download_cnt': sdty_id_download_cnt,
            'sdty_id_views_cnt': sdty_id_views_cnt,
            })

class browsedata(View):
    def get(self,request):
        template_name='studybrowse.html'

        observation_list = Study.objects.values(
    'project__id',
    'project__project_id',
    'project__Project_Title',
    'project__Description',
    'project__Thumnail_Image',
    'project__publication',
    'study_id',
    'no_images',
    'images_dir_size',
    'title',
    'summary',
    'licence_type',
    'release_date',
    'id',  # Assuming 'id' is the primary key field of the Study model
    'user__profile__organization__name',
    'user__profile__ftp_username'
).filter(db_status='D', submitter_status='S', reviewer_status='A').distinct().order_by('id')

        ########################################################
        ######### To display Study-wise downloads count ########
        ########################################################

        downloads_summary = DownloadCount.objects.values('study').annotate(total_downloads=Sum('download_count'))

        # Convert to dictionary
        sdty_id_download_cnt = {item['study']: item['total_downloads'] or 0 for item in downloads_summary}

        print(sdty_id_download_cnt)
        print()

        ########################################################
        ######### To display Study-wise views count ########
        ########################################################

        views_summary = StudyViewsCount.objects.values('study').annotate(total_downloads=Sum('view_count'))

        # Convert to dictionary
        sdty_id_views_cnt = {item['study']: item['total_downloads'] or 0 for item in views_summary}

        print(sdty_id_views_cnt)
        print()

        ########################################################
        ######### To display Study-wise number of images ########
        ########################################################

        img_numb_arr = experiments_distinct_fields.objects.filter(image_validation_status='Ok', db_status='D').values('Study_ID').annotate(sample_count=Count('Sample_Identifier'))

        #print(img_numb_arr)
        # Convert to dictionary: { Study_ID: sample_count }

        img_numb_dict = {item['Study_ID']: item['sample_count'] for item in img_numb_arr}
        print(img_numb_dict)
        print()

        for rec in observation_list:
            data_path_arr = '/IBIA/'+rec['user__profile__ftp_username']+'/IBIA/'+rec['project__project_id']+'/'+rec['study_id']+'/'

   
        print(observation_list.query)

    
     
        counttotal=observation_list.count()
        # paginator = Paginator(observation_list, counttotal) # Show 25 contacts per page.
        # page_number = request.GET.get('page')
        # page_obj = paginator.get_page(page_number)
        with connections['second_db'].cursor() as cursor:
            cursor.execute("SELECT * FROM my_table")
            rows = cursor.fetchall()
        
        return render(request, 'studybrowse.html', {           
            'observation_list':observation_list,
            'counttotal':counttotal,
            'img_numb_dict': img_numb_dict,
            'sdty_id_download_cnt': sdty_id_download_cnt,
            'sdty_id_views_cnt': sdty_id_views_cnt,
            })

def DownloadObservationFilelist(request, folder_name):
    # Construct the folder path
    print(folder_name)
    #folder_path = os.path.join(settings.MEDIA_ROOT, folder_name)
    folder_path = folder_name

    # Create the zip file path
    #zip_file_path = os.path.join(settings.MEDIA_ROOT, f'{folder_name}.zip')
    zip_file_path = f'{folder_name}.zip'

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

def news(request):### Display the dataset of the month
    #userid=str(request.user.pk)
    #print(userid)
    context={}
    latest_study = Study.objects.all().values('id', 'study_id', 'title', 'reviewer_status','no_images').filter(reviewer_status='A').order_by('-id').first()
    print(latest_study)
    context = {
            'latest_study': latest_study
    }
    return render (request, 'news.html', context)

def technical_stats(request):### Display the Technical Details statistics
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    ######################################################
    # Imaging technology-wise distribution of IBIA images
    ######################################################

    img_tech_id_nms_arr = imaging_types.objects.all().values('Imaging_Type_ID','Imaging_Type')
    img_tech_arr_stats = Study.objects.all().values('Imaging_Type_ID_id','no_images').filter(reviewer_status='A')
    #print(img_tech_arr_stats)
    #print(img_tech_id_nms_arr)

    # Step 1: Build a lookup table for Imaging_Type_ID to Imaging_Type
    id_to_type = {item['Imaging_Type_ID']: item['Imaging_Type'] for item in img_tech_id_nms_arr}

    # Step 2: Aggregate image counts by Imaging_Type_ID
    from collections import defaultdict

    type_image_totals = defaultdict(int)
    for entry in img_tech_arr_stats:
        type_id = entry['Imaging_Type_ID_id']
        count = int(entry['no_images'])
        type_image_totals[type_id] += count

    # Create and sort list of tuples
    sorted_data = sorted(
        [(id_to_type.get(k, f"{k}"), v) for k, v in type_image_totals.items()],
        key=lambda x: x[1],  # sort by count
        reverse=True
    )

    # Split back into separate lists
    labels, values = zip(*sorted_data) if sorted_data else ([], [])

    ############################################
    # Images File Format-wise Images Distribution
    ############################################

    approved_studies_list_arr = Study.objects.all().values('study_id').filter(reviewer_status='A',db_status='D').exclude(Imaging_Type_ID_id=6)

    if approved_studies_list_arr.exists():
        sample_identifiers_arr = experiments_distinct_fields.objects.all().values('Sample_Identifier').filter(Study_ID__in=approved_studies_list_arr,image_validation_status='Ok',db_status='D')
        print(sample_identifiers_arr)

        ext_counts = Counter(
            os.path.splitext(item['Sample_Identifier'])[1].lower().replace(".", "")
            for item in sample_identifiers_arr
        )
        ext_counts['dcm'] += 699360# May 1, 2026
        print(ext_counts)

        # Create and sort list of tuples
        ext_sorted_data = sorted(
            [(id_to_type.get(k, f"{k}"), v) for k, v in ext_counts.items()],
            key=lambda x: x[1],  # sort by count
            reverse=True
        )

        # Split back into separate lists
        ext_labels, ext_values = zip(*ext_sorted_data) if ext_sorted_data else ([], [])

        print(ext_labels)
        print(ext_values)

        #if ext_counts.exists():
         #   file_formats_freq_arr = defaultdict(list)
            #for format_row in ext_counts:

    context = {
            'labels_json': json.dumps(labels),
            'values_json': json.dumps(values),
            'ext_labels_json': json.dumps(ext_labels),## Image File Extension
            'ext_values_json': json.dumps(ext_values),## Image File Extension
    }
    return render (request, 'tstats.html', context)


def upload_stats(request):### Display the upload statistics
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    ############################################
    # Data submitter organizations
    ############################################

    #user_ids = sorted(set(Study.objects.filter(reviewer_status='A').values_list('user_id', flat=True)))
    #orgnization_ids = list(Profile.objects.filter(user_id__in=user_ids).values_list('organization_id', flat=True))
    #orgnization_names = list(Organization.objects.filter(id__in=orgnization_ids).values_list('name', flat=True))

    organization_names = list(Organization.objects.filter(profile__user__study__reviewer_status='A').values_list('name', flat=True).distinct())

   ############################################
    # Images File Format-wise Images Distribution
    ############################################

    img_tech_id_nms_arr = imaging_types.objects.all().values('Imaging_Type_ID','Imaging_Type')
    img_tech_arr_stats = Study.objects.all().values('Imaging_Type_ID_id','no_images').filter(reviewer_status='A')
    #print(img_tech_arr_stats)
    #print(img_tech_id_nms_arr)

    # Step 1: Build a lookup table for Imaging_Type_ID to Imaging_Type
    id_to_type = {item['Imaging_Type_ID']: item['Imaging_Type'] for item in img_tech_id_nms_arr}

    approved_studies_list_arr = Study.objects.all().values('study_id').filter(reviewer_status='A',db_status='D')
    if approved_studies_list_arr.exists():
        sample_identifiers_arr = experiments_distinct_fields.objects.all().values('Sample_Identifier').filter(Study_ID__in=approved_studies_list_arr,image_validation_status='Ok',db_status='D')
        print(sample_identifiers_arr)

        ext_counts = Counter(
            os.path.splitext(item['Sample_Identifier'])[1].lower()
            for item in sample_identifiers_arr
        )
        print(ext_counts)

        # Create and sort list of tuples
        ext_sorted_data = sorted(
            [(id_to_type.get(k, f"{k}"), v) for k, v in ext_counts.items()],
            key=lambda x: x[1],  # sort by count
            reverse=True
        )

        # Split back into separate lists
        ext_labels, ext_values = zip(*ext_sorted_data) if ext_sorted_data else ([], [])

        print(ext_labels)
        print(ext_values)

        #if ext_counts.exists():
         #   file_formats_freq_arr = defaultdict(list)
            #for format_row in ext_counts:

    ################################################
    # Access Licence Type-wise Images Distribution
    ################################################

    if approved_studies_list_arr.exists():
        qs = (
            Study.objects
            .annotate(
                images_num=Coalesce(
                    Cast(NullIf('no_images', Value('')), IntegerField()),
                    0
                )
            )
            .values('licence_type')
            .annotate(total_images=Sum('images_num'))
            .order_by('-total_images')
        )
        lic_labels = [row['licence_type'] or 'Unknown' for row in qs]
        lic_values = [row['total_images'] for row in qs]

    context = {
            'organization_names': organization_names,
            'ext_labels_json': json.dumps(ext_labels),## Image File Extension
            'ext_values_json': json.dumps(ext_values),## Image File Extension
            'lic_labels_json': json.dumps(lic_labels),## Access Licence Type
            'lic_values_json': json.dumps(lic_values),## Access Licence Type
    }
    return render (request, 'ustats.html', context)

def general_stats(request):### Display the general statistics
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    ############################################
    # Organism-wise distribution of IBIA images
    ############################################

    img_tech_id_nms_arr = imaging_types.objects.all().values('Imaging_Type_ID','Imaging_Type')
    img_tech_arr_stats = Study.objects.all().values('Imaging_Type_ID_id','no_images').filter(reviewer_status='A')
    #print(img_tech_arr_stats)
    #print(img_tech_id_nms_arr)

    # Step 1: Build a lookup table for Imaging_Type_ID to Imaging_Type
    id_to_type = {item['Imaging_Type_ID']: item['Imaging_Type'] for item in img_tech_id_nms_arr}

    from django.contrib.postgres.aggregates import ArrayAgg
    from collections import defaultdict

    study_ids = Study.objects.filter(reviewer_status='A').values_list('study_id', flat=True).exclude(Imaging_Type_ID_id=6)
    CT_study_img_count = Study.objects.filter(reviewer_status='A', Imaging_Type_ID_id=6).values_list('no_images', flat=True)## May 1, 2026

    sample_type_ids_organisms_name_arr = samples_common_fields.objects.all().values('Organism_Name','Taxon_ID').annotate(sample_ids=ArrayAgg('Sample_Type_ID', distinct=True)).filter(db_status='D', Study_ID__in=study_ids)
    #print(sample_type_ids_organisms_name_arr)

    org_smpl_ids_count = defaultdict(int)
    taxid_smpl_ids_count = defaultdict(int)
    phylum_smpl_ids_count = defaultdict(int)
    for res_arr in sample_type_ids_organisms_name_arr:
        #print(res_arr['Organism_Name'],res_arr['sample_ids'])
        org_nm = res_arr['Organism_Name']
        smple_ids = res_arr['sample_ids']
        taxid = res_arr['Taxon_ID']
        org_sample_ids_list = list(samples_distinct_fields.objects.filter(Sample_Type_ID_id__in=smple_ids, Study_ID__in=study_ids).values_list('Sample_ID_Display', flat=True))
        exp_smpl_ids_count = experiments_distinct_fields.objects.filter(Sample_ID__in=org_sample_ids_list,image_validation_status='Ok',db_status='D', Study_ID__in=study_ids).values('Sample_ID').count()
        #print(res_arr['Organism_Name'],exp_smpl_ids_count)
        # Create a dictionary dynamically
        if org_nm == 'Homo sapiens':
            org_smpl_ids_count[org_nm] = exp_smpl_ids_count + 699360# May 1, 2026
            taxid_smpl_ids_count[taxid] = exp_smpl_ids_count
        else:
            org_smpl_ids_count[org_nm] = exp_smpl_ids_count
            taxid_smpl_ids_count[taxid] = exp_smpl_ids_count
        #data = {item: count for item, count in zip(items, counts)}

        ############################################
        # Phylum-wise distribution of IBIA images
        ############################################

        if not taxid == 'N/A':
            from ete3 import NCBITaxa
            ncbi = NCBITaxa()  # First time may download database automatically
            #taxid = 9606  # Human
            lineage = ncbi.get_lineage(taxid)
            names = ncbi.get_taxid_translator(lineage)
            ranks = ncbi.get_rank(lineage)
            # Find phylum
            phylum = [names[t] for t in lineage if ranks[t] == 'phylum']
            print("Phylum:", phylum[0] if phylum else "Not found")
            phylum_final = phylum[0]
            phylum_smpl_ids_count[phylum_final] = phylum_smpl_ids_count[phylum_final]+taxid_smpl_ids_count[taxid]
        elif taxid == 'N/A':
            phylum_smpl_ids_count["N/A"] = phylum_smpl_ids_count["N/A"]+taxid_smpl_ids_count[taxid]

    # Create and sort list of tuples
    org_sorted_data = sorted(
        [(id_to_type.get(k, f"{k}"), v) for k, v in org_smpl_ids_count.items()],
        key=lambda x: x[1],  # sort by count
        reverse=True
    )

    # Split back into separate lists
    org_labels, org_values = zip(*org_sorted_data) if org_sorted_data else ([], [])

    phylum_smpl_ids_count['Chordata'] = phylum_smpl_ids_count['Chordata']+699360# May 1, 2026
    # Create and sort list of tuples
    phylum_sorted_data = sorted(
        [(id_to_type.get(k, f"{k}"), v) for k, v in phylum_smpl_ids_count.items()],
        key=lambda x: x[1],  # sort by count
        reverse=True
    )

    # Split back into separate lists
    phylum_labels, phylum_values = zip(*phylum_sorted_data) if phylum_sorted_data else ([], [])


    ############################################
    # Biological Entity-wise Images Distribution
    ############################################

    approved_studies_list_arr = Study.objects.all().values('study_id').filter(reviewer_status='A',db_status='D').exclude(Imaging_Type_ID_id=6)
    if approved_studies_list_arr.exists():
        samples_common_fields_arr = samples_common_fields.objects.all().values('Source_Organ','Sample_Type_ID').filter(Study_ID__in=approved_studies_list_arr,db_status='D').values('Source_Organ').annotate(sample_type_ids=ArrayAgg('Sample_Type_ID', distinct=True))
        #print(samples_common_fields_arr)

    source_organ_wise_samples = defaultdict(list)

    for row in samples_common_fields_arr:
        sm_tp_ids = row['sample_type_ids']
        source_organ_cnt = samples_distinct_fields.objects.all().values('Sample_Identifier').filter(Sample_Type_ID_id__in=sm_tp_ids,db_status='D').count()
        source_organ_wise_samples[row['Source_Organ']].append(source_organ_cnt)
    #print(source_organ_wise_samples)

    #source_organ_wise_samples['Multiple body regions'] = 699360# May 1, 2026
    source_organ_wise_samples['Multiple body regions'] = [699360]
    # Create and sort list of tuples
    organ_sorted_data = sorted(
        [(id_to_type.get(k, f"{k}"), v) for k, v in source_organ_wise_samples.items()],
        key=lambda x: x[1],  # sort by count
        reverse=True
    )

    # Split back into separate lists
    organ_labels, organ_values = zip(*organ_sorted_data) if organ_sorted_data else ([], [])

    context = {
            'org_labels_json': json.dumps(org_labels),
            'org_values_json': json.dumps(org_values),
            'phylum_labels_json': json.dumps(phylum_labels),
            'phylum_values_json': json.dumps(phylum_values),
            'organ_labels_json': json.dumps(organ_labels),## Biological Entity
            'organ_values_json': json.dumps(organ_values),## Biological Entity
    }
    return render (request, 'gstats.html', context)


import ipaddress
def is_private_ip(ip):
    try:
        return ipaddress.ip_address(ip).is_private
    except ValueError:
        return True

def download_stats(request):### Download Statistics
    #userid=str(request.user.pk)
    #print(userid)
    download_records = DownloadCount.objects.filter(
    Q(countryCode__isnull=True) | Q(countryCode='') |
    Q(country__isnull=True) | Q(country='') | Q(latitude__isnull=True) | Q(longitude__isnull=True)
    ).values('id', 'ip_address')
    print(download_records.query)
    for record in download_records:
        ip_address = record['ip_address']
        record_id = record['id']
        # Skip private or invalid IPs
        if is_private_ip(ip_address):
            print(f"Skipping private IP: {ip_address}")
            continue
        try:
            # response = requests.get(f"https://ipapi.co/{ip_address}/json/", timeout=5)
            # response = requests.get(f"http://ip-api.com/json/{ip_address}", timeout=5)
            response = requests.get(f"https://ipwhois.app/json/{ip_address}", timeout=5)
            if response.status_code == 200:
                data = response.json()
                # lat = data.get('latitude')
                # lon = data.get('longitude')
                # lat = data.get('lat')
                # lon = data.get('lon')
                # countryCode = data.get('countryCode')
                # country = data.get('country')
                lat = data.get('latitude')
                lon = data.get('longitude')
                countryCode = data.get('country_code')
                country = data.get('country')
                if countryCode is not None and country is not None:
                    DownloadCount.objects.filter(id=record_id).update(
                        countryCode=countryCode,
                        country=country,
                        latitude=lat,
                        longitude=lon,
                    )
                    print(f"Updated ID {record_id} with countryCode={countryCode}, country={country}")
                else:
                    print(f"Latitude/longitude not found for IP {ip_address}")
            else:
                print(f"Non-200 response for IP {ip_address}: {response.status_code}")
        except requests.RequestException as e:
            print(f"Request failed for IP {ip_address}: {e}")
    context={}

    ################################################
    # World-map Images Download Count
    ################################################

    data = DownloadCount.objects.values('countryCode', 'study').annotate(total_downloads=Sum('download_count')).order_by('countryCode', '-total_downloads')

    country_data = {}

    print(data)

    for entry in data:
        country_code = entry['countryCode']
        study_id = entry['study']
        total = entry['total_downloads']

        if not country_code:
            continue  # Skip entries without a country code

        if country_code not in country_data:
            country_data[country_code] = {
                "id": country_code,
                "threatened": 0,
                "updated": 0,
                "concatenated_data": ""
            }

        country_data[country_code]["threatened"] += total
        country_data[country_code]["updated"] += total
        country_data[country_code]["concatenated_data"] += f"Study {study_id}: Downloads {total}\n"

    # Convert the dict to a list for use in JS
    chart_data_map = list(country_data.values())

    context = {
            "chart_data_map": chart_data_map, ## World map downloads count
    }
    return render (request, 'dstats.html', context)

def study_details_browse(request, study_id):### Display Sample Records for Study ID (A part of Display Full Records)
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id


    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)

    rels_dt = stdy_credentials_arr[0]['release_date']
    print(rels_dt)

    today = datetime.now()
    today_date = today.date()
    print(today_date)

    if today_date <= rels_dt:### Check Release Date based access
        return redirect('studybrowse')

    if len(stdy_credentials_arr) >= 1:
        licence_type = stdy_credentials_arr[0]['licence_type']
        if licence_type == 'MA':#### Licence Type based access
           return redirect('studybrowse')
    else:
           return redirect('studybrowse')

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']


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

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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
    return render (request, 'study_details_browse.html', context)

def study_details_browse1(request, study_id):### Display Sample Records for Study ID (A part of Display Full Records)
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id


    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)

    rels_dt = stdy_credentials_arr[0]['release_date']
    print(rels_dt)

    today = datetime.now()
    today_date = today.date()
    print(today_date)

    if today_date <= rels_dt:### Check Release Date based access
        return redirect('studybrowse')

    if len(stdy_credentials_arr) >= 1:
        licence_type = stdy_credentials_arr[0]['licence_type']
        if licence_type == 'MA':#### Licence Type based access
           return redirect('studybrowse')
    else:
           return redirect('studybrowse')

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']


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

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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
    return render (request, 'study_details_browse1.html', context)

# def projectViewHome(request, pk):
#     project = Project.objects.filter(id=pk).order_by('id')
#     # print(nmrdescription)
#     # msdescription = get_object_or_404(MSDescription, study_id=pk).order_by('id')
#     if project:
#         return render(request, 'project_view.html', {'project': project[0]})
#     else:
        
#         return render(request, 'project_view.html', {'project': None})


def study_details_print(request, study_id):### Display Sample Records for Study ID (A part of Display Full Records)
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id


    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)

    rels_dt = stdy_credentials_arr[0]['release_date']
    print(rels_dt)

    today = datetime.now()
    today_date = today.date()
    print(today_date)

    if today_date <= rels_dt:### Check Release Date based access
        return redirect('studybrowse')

    if len(stdy_credentials_arr) >= 1:
        licence_type = stdy_credentials_arr[0]['licence_type']
        if licence_type == 'MA':
           return redirect('studybrowse')
    else:
           return redirect('studybrowse')

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']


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

    collaborators_arr = Collaborators.objects.all().values().order_by('id').filter(project_id=proj_pky, db_status='D')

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

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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
            'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values, 'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr, 'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2, 'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr, 'experiments_details_arr_2': experiments_details_arr_2, 'img_file_path_abs': img_file_path_abs, "today_date": now().strftime("%d %B %Y")
    }
    return render (request, 'study_details_print.html', context)

    '''
    # Render HTML template
    html_string = render_to_string("study_details_print.html", context)

    # Convert HTML → PDF
    html = HTML(
        string=html_string,
        base_url=request.build_absolute_uri('/')  # IMPORTANT for static files
    )

    pdf = html.write_pdf()

    # Return PDF response
    response = HttpResponse(pdf, content_type="application/pdf")
    response['Content-Disposition'] = 'inline; filename="output.pdf"'

    return response
    '''
    
def increment_download_count(request, study_id):
    # Get the user's IP address (consider the proxy headers if necessary)
    #ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')
    ip_address = ''
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip_address = x_forwarded_for.split(',')[0].strip()
        print('If: ',ip_address)
    else:
        ip_address = request.META.get('REMOTE_ADDR')
        print(ip_address)

    # Get or create the DownloadCount record
    download_count, created = DownloadCount.objects.get_or_create(ip_address=ip_address, study=study_id)

    if not created:
        # If the record already exists, increment the download count
        download_count.download_count += 1
        download_count.save()
    else:
        # If it's a new entry, initialize download count to 1
        download_count.download_count = 1
        download_count.save()

    # Return a JSON response indicating success
    return JsonResponse({'success': True})

def increment_views_count(request, study_id):
    # Get the user's IP address (consider the proxy headers if necessary)
    #ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')
    ip_address = ''
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip_address = x_forwarded_for.split(',')[0].strip()
    else:
        ip_address = request.META.get('REMOTE_ADDR')


    # Get or create the StudyViewsCount record
    views_count, created = StudyViewsCount.objects.get_or_create(ip_address=ip_address, study=study_id)

    if not created:
        # If the record already exists, increment the download count
        views_count.view_count += 1
        views_count.save()
    else:
        # If it's a new entry, initialize download count to 1
        views_count.view_count = 1
        views_count.save()

    # Return a JSON response indicating success
    return JsonResponse({'success': True})

'''
def study_details_url(request, study_id, shared_id):### Display Sample Records for Study ID (A part of Display Full Records)
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    # Get the user's IP address from the request
    #ip_address = request.META.get('REMOTE_ADDR')
    ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')

    # Get today's date
    today = timezone.now().date()

    # Check the number of unique IPs for the given study, action call, and today’s date
    ip_count_today = ActiveURl_IP_Perday.objects.filter(
        study=study_id,
        action_call='study_details_url',
        created__date=today
    ).values('ip_address').distinct().count()


    # Check if this IP already has an entry for the given study, action call, and today
    active_record = ActiveURl_IP_Perday.objects.filter(
        ip_address=ip_address,
        study=study_id,
        action_call='study_details_url',
        created__date=today
    ).first()

    if active_record:
        # If record exists, increment the download count
        active_record.download_count += 1
        active_record.save()
        # Optionally, add a message indicating download count increment
        # messages.success(request, "Download count incremented for your IP address.")
    else:
        # If more than 9 unique IPs, show an error message
        if ip_count_today >= 10:
            messages.error(request, "You cannot access the link today, the limit of 10 unique IPs has been reached.")
            return render(request, 'msg_access.html')  # Return to the message page or an appropriate page
        # If the IP doesn't exist, create a new record
        active_record = ActiveURl_IP_Perday.objects.create(
            ip_address=ip_address,
            study=study_id,
            share_data_id=shared_id,
            action_call='study_details_url',
            download_count=1
        )
        # Optionally, add a message for new record creation
        # messages.success(request, "Your IP has been recorded successfully.")



    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id


    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)
    url_str = request.GET.get('url','')
    print(url_str)
    url_db_status_arr = share_data.objects.all().values().filter(record_url_string=url_str)
    url_db_status_arr2 = share_data.objects.all().values().filter(record_url_string=url_str,user_status='D')

    if not url_db_status_arr:
        return redirect('studybrowse')
    elif url_db_status_arr2:
        return redirect('studybrowse')

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']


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

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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
            'url_str': url_str,'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values, 'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr, 'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2, 'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr, 'experiments_details_arr_2': experiments_details_arr_2, 'img_file_path_abs': img_file_path_abs
    }
    return render (request, 'study_details_url.html', context)
'''

def study_details_url(request, study_id, shared_id):### Display Sample Records for Study ID (A part of Display Full Records)
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    # Get the user's IP address from the request
    ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')
    # ip_address = request.META.get('REMOTE_ADDR')

    # Get today's date
    today = timezone.now().date()

    # Check the number of unique IPs for the given study, action call, and today’s date
    ip_count_today = ActiveURl_IP_Perday.objects.filter(
        study=study_id,
        action_call='study_details_url',
        created__date=today
    ).values('ip_address').distinct().count()


    # Check if this IP already has an entry for the given study, action call, and today
    active_record = ActiveURl_IP_Perday.objects.filter(
        ip_address=ip_address,
        study=study_id,
        action_call='study_details_url',
        created__date=today
    ).first()

    if active_record:
        # If record exists, increment the download count
        active_record.download_count += 1
        active_record.save()
        # Optionally, add a message indicating download count increment
        # messages.success(request, "Download count incremented for your IP address.")
    else:
        # If more than 3 unique IPs, show an error message
        if ip_count_today >= 5:
            messages.error(request, "You cannot access the link today, the limit of 5 unique IPs has been reached.")
            return render(request, 'msg_access.html')  # Return to the message page or an appropriate page
        # If the IP doesn't exist, create a new record
        active_record = ActiveURl_IP_Perday.objects.create(
            ip_address=ip_address,
            study=study_id,
            share_data_id=shared_id,
            action_call='study_details_url',
            download_count=1
        )
        # Optionally, add a message for new record creation
        # messages.success(request, "Your IP has been recorded successfully.")



    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id


    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)
    url_str = request.GET.get('url','')
    # print(url_str)
    url_db_status_arr = share_data.objects.all().values().filter(record_url_string=url_str)
    url_db_status_arr2 = share_data.objects.all().values().filter(record_url_string=url_str,user_status='D')

    if not url_db_status_arr:
        return redirect('studybrowse')
    elif url_db_status_arr2:
        return redirect('studybrowse')

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']


    ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
    # print(ftp_username_qs[0]['ftp_username'])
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
    # print(proj_pky)

    collaborators_arr = Collaborators.objects.all().values().order_by('id').filter(project_id=proj_pky, db_status='D')

    # print(collaborators_arr)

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

    page = request.GET.get('page', 1)
    paginator = Paginator(list(sample_ids_display.items()), 20)  # Show 10 items per page.

    # Correctly retrieve the page number from the request
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    # print(paginator.num_pages)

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


    #print(sample_ids_with_fld_codes_values)## Checked stored data values

    #print(customized_fld_nm_arr)### Headers prepared for table

#######################################
##### Experiment Details Code #########
#######################################

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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

    # print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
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

    # print('Total Records: ',len(experiments_details_arr))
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

    page = request.GET.get('page', 1)
    paginatorexp = Paginator(list(exp_ids_display.items()), 20)  # Show 10 items per page.

    # Correctly retrieve the page number from the request
    page_numberexp = request.GET.get('page')
    page_objexp = paginatorexp.get_page(page_numberexp)
    print("exp page: ",paginatorexp.num_pages)

    # Get the total number of pages
    total_pagesexp = paginatorexp.num_pages

    # Determine the range of pages to display (1 to 10, or the range near the current page)
    if total_pagesexp > 10:
        if page_objexp.number <= 5:  # If current page is near the beginning
            page_rangeexp = range(1, 11)
        elif page_objexp.number >= total_pagesexp - 5:  # If current page is near the end
            page_rangeexp = range(total_pagesexp - 9, total_pagesexp + 1)
        else:  # If current page is in the middle
            page_rangeexp = range(page_objexp.number - 4, page_objexp.number + 5)
    else:
        page_rangeexp = range(1, total_pagesexp + 1)


   # Correct the paginator logic
    paginatorimage = Paginator(experiments_details_arr_2, 10)
    page_numberimage = request.GET.get('page', 1)  # Default to page 1 if not provided

    # Ensure the page number is an integer
    try:
        page_numberimage = int(page_numberimage)
    except (ValueError, TypeError):
        page_numberimage = 1  # Default to page 1 if invalid

    # Get the page object
    page_objimage = paginatorimage.get_page(page_numberimage)

    ########## Code for histopathology images tiff/tif to jpg conversion (Thumbnail)

    print(page_objimage)

    for item in page_objimage.object_list:
        print(item['images_fnm_path'])
        ffnm_pth = item['images_fnm_path']

        # Retrieve the file name
        file_name = os.path.basename(ffnm_pth)

        if file_name.endswith('.tif') or file_name.endswith('.tiff') or file_name.endswith('.JPG'):

            file_name_without_extnsn = Path(file_name).stem

            # Retrieve the file directory path
            directory_path = os.path.dirname(ffnm_pth)

            # Create path for converted images directory
            directory_path_converted_img = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{directory_path}/ConvertedImages'

            #print(directory_path,": ",file_name)
            #print(directory_path_converted_img,": ",file_name)

            # Create the directory if it doesn't exist
            Path(directory_path_converted_img).mkdir(parents=True, exist_ok=True)

            original_file_with_path = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{ffnm_pth}'
            converted_file_with_path = f'{directory_path_converted_img}/{file_name_without_extnsn}.jpg'
            print(original_file_with_path,converted_file_with_path)

            if not os.path.exists(converted_file_with_path):
                convert_tiff_to_jpg(original_file_with_path, converted_file_with_path)

    # Get total pages
    total_pagesimage = paginatorimage.num_pages

    # Determine the range of pages to display
    if total_pagesimage > 10:
        if page_objimage.number <= 5:  # If current page is near the beginning
            page_rangeimage = range(1, 11)
        elif page_objimage.number >= total_pagesimage - 5:  # If current page is near the end
            page_rangeimage = range(total_pagesimage - 9, total_pagesimage + 1)
        else:  # If current page is in the middle
            page_rangeimage = range(page_objimage.number - 4, page_objimage.number + 5)
    else:
        page_rangeimage = range(1, total_pagesimage + 1)

    table_type = request.GET.get('table')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        if table_type == 'Sample':

            print("sample pagination")

            sample_details_arr = samples_distinct_fields.objects.all().values('Project_ID','Sample_ID_Display','Sample_Type_ID','Field_ids_list','Field_values_list').filter(Study_ID=study_id,user_id=userid,db_status='D')
            sample_type_details_arr = samples_common_fields.objects.all().values('Project_ID','Study_ID','Sample_Type_ID','Sample_Type_ID_Display','Organism_Name','Taxon_ID','Source_Organ','Laterality','Source_Tissue','Source_Cell','Cell_Organelle').filter(Study_ID=study_id,user_id=userid,db_status='D')
            pro_id_stud_id_arr  = samples_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()
            field_ids_list_arr  = samples_distinct_fields.objects.all().values('Field_ids_list').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()

            samples_master_fld_id_nm  = samples_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')### Field ids and names

            proj_ky = sample_details_arr[0]['Project_ID']

            proj_details_arr = Project.objects.all().values().filter(project_id=proj_ky)
            proj_pky = proj_details_arr[0]['id']
            # print(proj_pky)

            collaborators_arr = Collaborators.objects.all().values().order_by('id').filter(project_id=proj_pky, db_status='D')

            # print(collaborators_arr)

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

            page = request.GET.get('page', 1)
            paginator = Paginator(list(sample_ids_display.items()), 20)  # Show 10 items per page.

            # Correctly retrieve the page number from the request
            page_number = request.GET.get('page')
            page_obj = paginator.get_page(page_number)
            # print(paginator.num_pages)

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
            # Load data for table 1
            table_data = {
                'page_obj': page_obj,
                'customized_fld_nm_arr': customized_fld_nm_arr,
                'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values,
                'page_range': page_range
            }
            template_name = 'sample_template.html'  # The template used to render the table

            return JsonResponse({
            'html': render_to_string('sample_template.html', {'page_obj': page_obj, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values,'page_range': page_range, }),

            })

        elif table_type == 'Exp':
            # Load data for table 2
            experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D')
            experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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

            # print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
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

            # print('Total Records: ',len(experiments_details_arr))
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

            page = request.GET.get('page', 1)
            paginatorexp = Paginator(list(exp_ids_display.items()), 20)  # Show 10 items per page.

            # Correctly retrieve the page number from the request
            page_numberexp = request.GET.get('page')
            page_objexp = paginatorexp.get_page(page_numberexp)
            print(paginatorexp.num_pages)

            # Get the total number of pages
            total_pagesexp = paginatorexp.num_pages

            # Determine the range of pages to display (1 to 10, or the range near the current page)
            if total_pagesexp > 10:
                if page_objexp.number <= 5:  # If current page is near the beginning
                    page_rangeexp = range(1, 11)
                elif page_objexp.number >= total_pagesexp - 5:  # If current page is near the end
                    page_rangeexp = range(total_pagesexp - 9, total_pagesexp + 1)
                else:  # If current page is in the middle
                    page_rangeexp = range(page_objexp.number - 4, page_objexp.number + 5)
            else:
                page_rangeexp = range(1, total_pagesexp + 1)

            table_data = {
                'page_objexp': page_objexp,
                'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr,
                'exp_ids_display': exp_ids_display,
                'page_rangeexp': page_rangeexp
            }
            template_name = 'experiment_template.html'  # The template used to render the table

            return JsonResponse({
            'html': render_to_string('experiment_template.html', {'page_objexp': page_objexp, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr,
            'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr,
            'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr,
            'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2,
            'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr,
            'page_rangeexp': page_rangeexp, }),

            })

        elif table_type == 'Img':


            sid = study_id


            stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)
            url_str = request.GET.get('url','')
            # print(url_str)
            url_db_status_arr = share_data.objects.all().values().filter(record_url_string=url_str)


            if not url_db_status_arr:
                return redirect('studybrowse')

            # Fetch additional experiment details
            updated_images_status_arr = experiments_distinct_fields.objects.all().values(
                'Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display',
                'images_fnm_path', 'images_md_checksum', 'image_validation_status',
                'image_file_size', 'images_md_checksum_cal', 'user_id'
            ).filter(Study_ID=study_id)

            pid_final = updated_images_status_arr[0]['Project_ID']
            userid = updated_images_status_arr[0]['user_id']

            # Get FTP username
            ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
            ftp_user = ftp_username_qs[0]['ftp_username']

            # Construct the absolute path for the image
            img_file_path_abs = f'/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/'

            # Fetch experiments details for the study
            experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(
                Study_ID=study_id, user_id=userid, db_status='D'
            ).order_by('Experiment_ID')  # Ensure it's ordered
            # Load data for table 2
            # experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D')


            paginatorimage = Paginator(experiments_details_arr_2, 10)
            page_numberimage = request.GET.get('page', 1)  # Default to page 1 if not provided

            # Ensure the page number is an integer
            try:
                page_numberimage = int(page_numberimage)
            except (ValueError, TypeError):
                page_numberimage = 1  # Default to page 1 if invalid

            # Get the page object
            page_objimage = paginatorimage.get_page(page_numberimage)

            ########## Code for histopathology images tiff/tif to jpg conversion (Thumbnail)

            print(page_objimage)

            for item in page_objimage.object_list:
                print(item['images_fnm_path'])
                ffnm_pth = item['images_fnm_path']

                # Retrieve the file name
                file_name = os.path.basename(ffnm_pth)

                if file_name.endswith('.tif') or file_name.endswith('.tiff'):

                    file_name_without_extnsn = Path(file_name).stem

                    # Retrieve the file directory path
                    directory_path = os.path.dirname(ffnm_pth)

                    # Create path for converted images directory
                    directory_path_converted_img = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{directory_path}/ConvertedImages'

                    #print(directory_path,": ",file_name)
                    #print(directory_path_converted_img,": ",file_name)

                    # Create the directory if it doesn't exist
                    Path(directory_path_converted_img).mkdir(parents=True, exist_ok=True)

                    original_file_with_path = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{ffnm_pth}'
                    converted_file_with_path = f'{directory_path_converted_img}/{file_name_without_extnsn}.jpg'
                    print(original_file_with_path,converted_file_with_path)

                    if not os.path.exists(converted_file_with_path):
                        convert_tiff_to_jpg(original_file_with_path, converted_file_with_path)

            # Get total pages
            addibia=f'ibia'
            total_pagesimage = paginatorimage.num_pages

            # Determine the range of pages to display
            if total_pagesimage > 10:
                if page_objimage.number <= 5:  # If current page is near the beginning
                    page_rangeimage = range(1, 11)
                elif page_objimage.number >= total_pagesimage - 5:  # If current page is near the end
                    page_rangeimage = range(total_pagesimage - 9, total_pagesimage + 1)
                else:  # If current page is in the middle
                    page_rangeimage = range(page_objimage.number - 4, page_objimage.number + 5)
            else:
                page_rangeimage = range(1, total_pagesimage + 1)

            return JsonResponse({
                'html': render_to_string('image_template-study.html', {
                    'url_str': url_str,
                    'page_objimage': page_objimage,
                    'experiments_details_arr_2': experiments_details_arr_2,
                    'addibia': addibia,
                    'img_file_path_abs': img_file_path_abs,
                    'page_rangeimage': page_rangeimage,
                }),
            })



        # elif table_type == 'table3':
        #     # Load data for table 3
        #     table_data = load_table3_data()  # Replace with your actual data loading logic
        #     template_name = 'table3_template.html'  # The template used to render the table

        else:
            # Default case, if an unrecognized table type is provided
            table_data = None
            template_name = 'error_template.html'  # An error template in case of invalid table selection
            return JsonResponse({
            'html': render_to_string('error_template.html', None),

             })

    context = {
            'url_str': url_str,'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr,
            'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values,
            'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr,
            'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr,
            'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr,
            'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2,
            'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr,
            'experiments_details_arr_2': experiments_details_arr_2, 'img_file_path_abs': img_file_path_abs
   , 'page_obj': page_obj,'page_range': page_range,'page_objexp':page_objexp,'page_rangeexp':page_rangeexp ,
   'page_objimage': page_objimage,'page_rangeimage': page_rangeimage, }
    return render (request, 'study_details_url.html', context)

def openslide_display_image(request, file_id):
    # List of known User-Agent strings for wget, curl, etc.
    blocked_user_agents = [
        'wget', 'curl', 'python-requests', 'python', 'libwww-perl', 'HTTrack', 'bot',
    ]

    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()

    # Check if the User-Agent matches one of the blocked tools
    if any(blocked_agent in user_agent for blocked_agent in blocked_user_agents):
        return HttpResponseForbidden("Automated downloads are not allowed.")

    # Get the file object or handle not found error
    #file_path = 'path/to/your/files/example_file.pdf'
    file_id = urlsafe_base64_decode(file_id).decode('utf-8')
    print(file_id)

    # Fetch additional experiment details
    updated_images_status_arr = experiments_distinct_fields.objects.all().values(
        'Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'Sample_Identifier',
        'images_fnm_path', 'images_md_checksum', 'image_validation_status',
        'image_file_size', 'images_md_checksum_cal', 'user_id'
    ).filter(pk=file_id, db_status='D')

    pid_final = updated_images_status_arr[0]['Project_ID']
    sid = updated_images_status_arr[0]['Study_ID']
    fnm = updated_images_status_arr[0]['Sample_Identifier']
    fnm_path = updated_images_status_arr[0]['images_fnm_path']
    userid = updated_images_status_arr[0]['user_id']

    # Get FTP username
    ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
    ftp_user = ftp_username_qs[0]['ftp_username']

    # Construct the absolute path for the image
    #file_path = f'/home/ibdc/ibia/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{fnm_path}/{fnm}'
    file_path = f'/IBIA/{ftp_user}/IBIA/{pid_final}/{sid}/{fnm_path}'

    #subprocess.call(['sh', 'run_openslide.sh', file_path])


 #   print(file_path)
#    return redirect('http://10.74.0.87:5000/')
    #print(fnm)

def run_shell_script(request):
    # Path to your shell script

    context = {}

    return render(request, 'test_img.html', context)

    '''
    response = requests.get('http://10.74.0.87:5000/')
    return HttpResponse(response.text)
    script_path = os.path.join(os.path.dirname(__file__), 'scripts', 'run_openslide.sh')

    try:
        # Run the shell script using subprocess
        result = subprocess.check_output([script_path], stderr=subprocess.STDOUT, shell=True)
        result = result.decode('utf-8')  # Decode output to string
        slidefile = "/home/ibdc/ibia/media/data/IBDCI_100003/IBIA/IBIAP_1000000010/HISTOS_1000000014/thyroid_lesions/STAGE1_BTID/ET_BTID/ET_Follicles/ET_Follicles_2824.tiff"
        slidefile = str(slidefile)

        if os.path.exists(slidefile):
            result = slide = open_slide(slidefile)
        else:
            raise FileNotFoundError(f"Slide file not found: {slidefile}")

        # Return the output of the script in an HTTP response
        return HttpResponse(f"Script output: {result}")

    except subprocess.CalledProcessError as e:
        # Handle any errors that occur while running the script
        return HttpResponse(f"Error running script: {e.output.decode('utf-8')}", status=500)
    '''

def download_file(request, file_id):
    # List of known User-Agent strings for wget, curl, etc.
    blocked_user_agents = [
        'wget', 'curl', 'python-requests', 'python', 'libwww-perl', 'HTTrack', 'bot',
    ]

    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()

    # Check if the User-Agent matches one of the blocked tools
    if any(blocked_agent in user_agent for blocked_agent in blocked_user_agents):
        return HttpResponseForbidden("Automated downloads are not allowed.")

    # Get the file object or handle not found error
    #file_path = 'path/to/your/files/example_file.pdf'
    file_id = urlsafe_base64_decode(file_id).decode('utf-8')
    print(file_id)

    # Fetch additional experiment details
    updated_images_status_arr = experiments_distinct_fields.objects.all().values(
        'Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'Sample_Identifier',
        'images_fnm_path', 'images_md_checksum', 'image_validation_status',
        'image_file_size', 'images_md_checksum_cal', 'user_id'
    ).filter(pk=file_id, db_status='D')

    pid_final = updated_images_status_arr[0]['Project_ID']
    sid = updated_images_status_arr[0]['Study_ID']
    fnm = updated_images_status_arr[0]['Sample_Identifier']
    fnm_path = updated_images_status_arr[0]['images_fnm_path']
    userid = updated_images_status_arr[0]['user_id']

    # Get FTP username
    ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
    ftp_user = ftp_username_qs[0]['ftp_username']

    # Construct the absolute path for the image
    file_path = f'/home/ibdc/ibia/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{fnm_path}'

    print(file_path)
    print(fnm)

    # Check if the file exists
    if not os.path.exists(file_path):
        raise Http404("File does not exist")

    # Open the file in binary mode
    file = open(file_path, 'rb')
    
    # Return the file as a downloadable response
    response = FileResponse(file, as_attachment=True, filename=fnm)
    return response

@csrf_protect
def img_details_url(request, study_id, shared_id):
    # List of known User-Agent strings for wget, curl, etc.
    blocked_user_agents = [
        'wget', 'curl', 'python-requests', 'python', 'libwww-perl', 'HTTrack', 'bot',
    ]

    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()

    # Check if the User-Agent matches one of the blocked tools
    if any(blocked_agent in user_agent for blocked_agent in blocked_user_agents):
        return HttpResponseForbidden("Automated downloads are not allowed.")

    context = {}

    # Get the user's IP address from the request
    #ip_address = request.META.get('REMOTE_ADDR')
    ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')

    # Get today's date
    today = timezone.now().date()

    # Check the number of unique IPs for the given study, action call, and today’s date
    ip_count_today = ActiveURl_IP_Perday.objects.filter(
        study=study_id,
        action_call='img_details_url',
        created__date=today
    ).values('ip_address').distinct().count()

    # Proceed to create or update the record for this IP
    # try:
    #     share_data_obj = share_data.objects.get(id=shared_id, Study_ID=study_id)
    # except share_data.DoesNotExist:
    #     messages.error(request, "The requested study or share data does not exist.")
    #     return render(request, 'msg_access.html')  # Display the error page if no matching share_data is found

    # Check if this IP already has an entry for the given study, action call, and today
    active_record = ActiveURl_IP_Perday.objects.filter(
        ip_address=ip_address,
        study=study_id,
        action_call='img_details_url',
        created__date=today
    ).first()

    if active_record:
        # If record exists, increment the download count
        active_record.download_count += 1
        active_record.save()
        # Optionally, add a message indicating download count increment
        # messages.success(request, "Download count incremented for your IP address.")
    else:
        # If more than 3 unique IPs, show an error message
        if ip_count_today >= 10:
            messages.error(request, "You cannot access the link today, the limit of 10 unique IPs has been reached.")
            return render(request, 'msg_access.html')  # Return to the message page or an appropriate page
        # If the IP doesn't exist, create a new record
        active_record = ActiveURl_IP_Perday.objects.create(
            ip_address=ip_address,
            study=study_id,
            share_data_id=shared_id,
            action_call='img_details_url',
            download_count=1
        )
        # Optionally, add a message for new record creation
        # messages.success(request, "Your IP has been recorded successfully.")

    #################################
    # Images Absolute Path Code Start
    #################################

    sid = study_id
    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)
    url_str = request.GET.get('url', '')

    # Fetch the share data URL and check its status
    url_db_status_arr = share_data.objects.all().values().filter(images_url_string=url_str)
    url_db_status_arr2 = share_data.objects.all().values().filter(images_url_string=url_str,user_status='D')

    if not url_db_status_arr:
        return redirect('studybrowse')
    elif url_db_status_arr2:
        return redirect('studybrowse')

    # Fetch additional experiment details
    updated_images_status_arr = experiments_distinct_fields.objects.all().values(
        'Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display',
        'images_fnm_path', 'images_md_checksum', 'image_validation_status',
        'image_file_size', 'images_md_checksum_cal', 'user_id'
    ).filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']

    # Get FTP username
    ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
    ftp_user = ftp_username_qs[0]['ftp_username']

    # Construct the absolute path for the image
    img_file_path_abs = f'/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/'

    # Fetch experiments details for the study
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(
        Study_ID=study_id, user_id=userid, db_status='D'
    ).order_by('Experiment_ID')

    print("BASE_DIR: ",BASE_DIR)

    page = request.GET.get('page', 1)
    paginator = Paginator(experiments_details_arr_2, 20)  # Show 20 items per page.

    # Correctly retrieve the page number from the request
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    #print(page_obj.object_list[0]['images_fnm_path'])

    ########## Code for histopathology images tiff/tif to jpg conversion (Thumbnail)

    for item in page_obj.object_list:
        #print(item['images_fnm_path'])
        ffnm_pth = item['images_fnm_path']

        # Retrieve the file name
        file_name = os.path.basename(ffnm_pth)

        if file_name.endswith('.tif') or file_name.endswith('.tiff') or file_name.endswith('.JPG'):

            file_name_without_extnsn = Path(file_name).stem

            # Retrieve the file directory path
            directory_path = os.path.dirname(ffnm_pth)

            # Create path for converted images directory
            directory_path_converted_img = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{directory_path}/ConvertedImages'

            #print(directory_path,": ",file_name)
            #print(directory_path_converted_img,": ",file_name)

            # Create the directory if it doesn't exist
            Path(directory_path_converted_img).mkdir(parents=True, exist_ok=True)

            original_file_with_path = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{ffnm_pth}'
            converted_file_with_path = f'{directory_path_converted_img}/{file_name_without_extnsn}.jpg'
            #print(original_file_with_path,converted_file_with_path)

            if not os.path.exists(converted_file_with_path):
                convert_tiff_to_jpg(original_file_with_path, converted_file_with_path)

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
        'page_obj':page_obj,
        'page_range':page_range,
        'url_str': url_str,
        'experiments_details_arr_2': experiments_details_arr_2,
        'img_file_path_abs': img_file_path_abs
    }

    # Render the template
    return render(request, 'img_details_url.html', context)

def download_sample_table(request, study_id, shared_id):
    userid = samples_distinct_fields.objects.filter(
        Study_ID=study_id, db_status='D'
    ).values_list('user_id', flat=True).first()

    sample_details_arr = samples_distinct_fields.objects.filter(
        Study_ID=study_id, user_id=userid, db_status='D'
    ).values('Sample_ID_Display', 'Sample_Type_ID', 'Field_ids_list', 'Field_values_list')

    sample_type_details_arr = samples_common_fields.objects.filter(
        Study_ID=study_id, user_id=userid, db_status='D'
    ).values('Sample_Type_ID', 'Sample_Type_ID_Display')

    sample_type_map = {
        x['Sample_Type_ID']: x['Sample_Type_ID_Display'] for x in sample_type_details_arr
    }

    master_fields = samples_master.objects.filter(
        db_status='D'
    ).values('Field_ID', 'Field_Name')

    field_name_map = {str(f['Field_ID']): f['Field_Name'] for f in master_fields}

    # Collect all unique field IDs
    all_field_ids = set()
    for s in sample_details_arr:
        all_field_ids.update(str(f) for f in s['Field_ids_list'].split('#'))

    field_ids = sorted(
        [fid for fid in all_field_ids if fid not in ['P', 'S', 'SMT']],
        key=lambda x: int(x)
    )

    # Create Excel workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Sample Table"

    # Header
    headers = ['Sample Type ID', 'Sample ID'] + [
        field_name_map.get(fid, f"Field_{fid}") for fid in field_ids
    ]
    ws.append(headers)

    # Rows
    for s in sample_details_arr:
        sample_id = s['Sample_ID_Display']
        sample_type_disp = sample_type_map.get(s['Sample_Type_ID'], "N/A")

        fld_ids = s['Field_ids_list'].split('#')
        fld_vals = s['Field_values_list'].split('#')
        fld_map = dict(zip(fld_ids, fld_vals))

        row = [sample_type_disp, sample_id] + [fld_map.get(fid, 'N/A') for fid in field_ids]
        ws.append(row)

    # Auto-size columns
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[column].width = max_length + 2

    # Write to in-memory buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    # Return HTTP response
    response = HttpResponse(
        #buffer.getvalue(),
        buffer.read(),
        #content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        content_type='application/ms-excel'
    )
    filename = f"Samples_{study_id}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    return response

def download_image_table(request, study_id, shared_id):
    # Validate shared_id to prevent unauthorized access
    url_status_arr = share_data.objects.filter(record_url_string=shared_id)
    if not url_status_arr.exists():
        return HttpResponse("Unauthorized or Invalid link", status=403)

    # Fetch related image data for the given study
    image_qs = experiments_distinct_fields.objects.filter(Study_ID=study_id).order_by('Experiment_ID')

    if not image_qs.exists():
        return HttpResponse("No image records found.", status=404)

    # Create workbook and worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Image Samples"

    # Define header
    headers = ['Experiment ID', 'Image File Path', 'Image Size (Bytes)', 'File Name']
    ws.append(headers)

    for obj in image_qs:
        experiment_id = obj.Experiment_ID_Display
        image_path = obj.images_fnm_path
        image_size = obj.image_file_size or ''
        filename = image_path.split('/')[-1] if image_path else ''

        ws.append([experiment_id, image_path, image_size, filename])

    # Auto-adjust column widths
    for col in ws.columns:
        max_length = max(len(str(cell.value)) if cell.value else 0 for cell in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = max_length + 2

    # Prepare HTTP response
    response = HttpResponse(
        content_type='application/ms-excel'
    )
    filename = f"Images_Metadata_{study_id}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    # Save Excel to response
    wb.save(response)
    return response


def download_exp_table(request, study_id, shared_id):
    url_str = shared_id

    # Validate the URL string (optional)
    if not share_data.objects.filter(record_url_string=url_str).exists():
        return redirect('studybrowse')

    # Get data for Excel generation
    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id, db_status='D')
    if not experiments_details_arr:
        return HttpResponse("No data found for the given study.")

    userid = experiments_details_arr[0].user_id

    experiments_type_details_arr = experiments_common_fields.objects.filter(Study_ID=study_id, user_id=userid, db_status='D')
    exp_typ_id_pk_disp_arr = {e.Experiment_Type_ID: e.Experiment_Type_ID_Display for e in experiments_type_details_arr}

    exp_field_ids_list_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id, user_id=userid, db_status='D').values_list('Field_ids_list', flat=True).distinct()
    experiments_master_fld_id_nm = experiments_master.objects.filter(db_status='D').values('Field_ID', 'Field_Name')
    experiments_master_fld_id_nm_arr = {str(f['Field_ID']): f['Field_Name'] for f in experiments_master_fld_id_nm}

    # Get unique field list from all records
    unique_field_ids = set()
    for field_id_str in exp_field_ids_list_arr:
        unique_field_ids.update(filter(None, field_id_str.split("#")))
    # Exclude system fields
    excluded_ids = {'P', 'S', 'SM', 'SI', 'IFN', 'MD'}
    unique_field_ids = [fid for fid in unique_field_ids if fid not in excluded_ids]

    # Prepare field names in header
    field_headers = [(fid, experiments_master_fld_id_nm_arr.get(fid, f'Field_{fid}')) for fid in unique_field_ids]

    # Start Excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Experiment Table"

    # Header
    headers = ['Sample ID', 'Experiment Type ID', 'Experiment ID'] + [f[1] for f in field_headers]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # Rows
    for exp in experiments_details_arr:
        row = [
            exp.Sample_ID,
            exp_typ_id_pk_disp_arr.get(exp.Experiment_Type_ID_id, "N/A"),
            exp.Experiment_ID_Display
        ]

        # Extract field values
        field_ids = str(exp.Field_ids_list).split("#")
        field_vals = str(exp.Field_values_list).split("#")
        fld_map = dict(zip(field_ids, field_vals))

        for fid, _ in field_headers:
            row.append(fld_map.get(fid, 'N/A'))

        ws.append(row)

    # Adjust column widths
    for col_num, column_cells in enumerate(ws.columns, 1):
        length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
        ws.column_dimensions[get_column_letter(col_num)].width = length + 2

    # Prepare response
    response = HttpResponse(
        content_type='application/ms-excel'
    )
    filename = f"Experiments_{study_id}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response

def study_details_browse_l(request, study_id):### Display Sample Records for Study ID (A part of Display Full Records)
    #userid=str(request.user.pk)
    #print(userid)
    context={}

    sid = study_id


    stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)

    rels_dt = stdy_credentials_arr[0]['release_date']
    print(rels_dt)

    today = datetime.now()
    today_date = today.date()
    print(today_date)

    if today_date <= rels_dt:### Check Release Date based access
        return redirect('studybrowse')

    if len(stdy_credentials_arr) >= 1:
        licence_type = stdy_credentials_arr[0]['licence_type']
        if licence_type == 'MA':#### Licence Type based access
           return redirect('studybrowse')
    else:
           return redirect('studybrowse')

    # Get the user's IP address from the request

    #################################
    # Images Absolute Path Code Start
    #################################

    updated_images_status_arr = experiments_distinct_fields.objects.all().values('Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display', 'images_fnm_path', 'images_md_checksum', 'image_validation_status', 'image_file_size', 'images_md_checksum_cal','user_id').filter(Study_ID=study_id)

    pid_final = updated_images_status_arr[0]['Project_ID']
    userid = updated_images_status_arr[0]['user_id']


    ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
    # print(ftp_username_qs[0]['ftp_username'])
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
    # print(proj_pky)

    collaborators_arr = Collaborators.objects.all().values().order_by('id').filter(project_id=proj_pky, db_status='D')

    # print(collaborators_arr)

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

    page = request.GET.get('page', 1)
    paginator = Paginator(list(sample_ids_display.items()), 20)  # Show 10 items per page.

    # Correctly retrieve the page number from the request
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    # print(paginator.num_pages)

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


    #print(sample_ids_with_fld_codes_values)## Checked stored data values

    #print(customized_fld_nm_arr)### Headers prepared for table

#######################################
##### Experiment Details Code #########
#######################################

    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D')
    experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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

    # print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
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

    # print('Total Records: ',len(experiments_details_arr))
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

    page = request.GET.get('page', 1)
    paginatorexp = Paginator(list(exp_ids_display.items()), 20)  # Show 10 items per page.

    # Correctly retrieve the page number from the request
    page_numberexp = request.GET.get('page')
    page_objexp = paginatorexp.get_page(page_numberexp)
    print("exp page: ",paginatorexp.num_pages)

    # Get the total number of pages
    total_pagesexp = paginatorexp.num_pages

    # Determine the range of pages to display (1 to 10, or the range near the current page)
    if total_pagesexp > 10:
        if page_objexp.number <= 5:  # If current page is near the beginning
            page_rangeexp = range(1, 11)
        elif page_objexp.number >= total_pagesexp - 5:  # If current page is near the end
            page_rangeexp = range(total_pagesexp - 9, total_pagesexp + 1)
        else:  # If current page is in the middle
            page_rangeexp = range(page_objexp.number - 4, page_objexp.number + 5)
    else:
        page_rangeexp = range(1, total_pagesexp + 1)


   # Correct the paginator logic
    paginatorimage = Paginator(experiments_details_arr_2, 10)
    page_numberimage = request.GET.get('page', 1)  # Default to page 1 if not provided

    # Ensure the page number is an integer
    try:
        page_numberimage = int(page_numberimage)
    except (ValueError, TypeError):
        page_numberimage = 1  # Default to page 1 if invalid

    # Get the page object
    page_objimage = paginatorimage.get_page(page_numberimage)

    ########## Code for histopathology images tiff/tif to jpg conversion (Thumbnail)

    print(page_objimage)

    for item in page_objimage.object_list:
        print(item['images_fnm_path'])
        ffnm_pth = item['images_fnm_path']

        # Retrieve the file name
        file_name = os.path.basename(ffnm_pth)

        if file_name.endswith('.tif') or file_name.endswith('.tiff') or file_name.endswith('.JPG'):

            file_name_without_extnsn = Path(file_name).stem

            # Retrieve the file directory path
            directory_path = os.path.dirname(ffnm_pth)

            # Create path for converted images directory
            directory_path_converted_img = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{directory_path}/ConvertedImages'

            #print(directory_path,": ",file_name)
            #print(directory_path_converted_img,": ",file_name)

            # Create the directory if it doesn't exist
            Path(directory_path_converted_img).mkdir(parents=True, exist_ok=True)

            original_file_with_path = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{ffnm_pth}'
            converted_file_with_path = f'{directory_path_converted_img}/{file_name_without_extnsn}.jpg'
            print(original_file_with_path,converted_file_with_path)

            if not os.path.exists(converted_file_with_path):
                convert_tiff_to_jpg(original_file_with_path, converted_file_with_path)

    # Get total pages
    total_pagesimage = paginatorimage.num_pages

    # Determine the range of pages to display
    if total_pagesimage > 10:
        if page_objimage.number <= 5:  # If current page is near the beginning
            page_rangeimage = range(1, 11)
        elif page_objimage.number >= total_pagesimage - 5:  # If current page is near the end
            page_rangeimage = range(total_pagesimage - 9, total_pagesimage + 1)
        else:  # If current page is in the middle
            page_rangeimage = range(page_objimage.number - 4, page_objimage.number + 5)
    else:
        page_rangeimage = range(1, total_pagesimage + 1)

    table_type = request.GET.get('table')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        if table_type == 'Sample':

            print("sample pagination")

            sample_details_arr = samples_distinct_fields.objects.all().values('Project_ID','Sample_ID_Display','Sample_Type_ID','Field_ids_list','Field_values_list').filter(Study_ID=study_id,user_id=userid,db_status='D')
            sample_type_details_arr = samples_common_fields.objects.all().values('Project_ID','Study_ID','Sample_Type_ID','Sample_Type_ID_Display','Organism_Name','Taxon_ID','Source_Organ','Laterality','Source_Tissue','Source_Cell','Cell_Organelle').filter(Study_ID=study_id,user_id=userid,db_status='D')
            pro_id_stud_id_arr  = samples_distinct_fields.objects.all().values('Project_ID', 'Study_ID').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()
            field_ids_list_arr  = samples_distinct_fields.objects.all().values('Field_ids_list').filter(Study_ID=study_id,user_id=userid, db_status='D').distinct()

            samples_master_fld_id_nm  = samples_master.objects.all().values('Field_ID', 'Field_Name').filter(db_status='D')### Field ids and names

            proj_ky = sample_details_arr[0]['Project_ID']

            proj_details_arr = Project.objects.all().values().filter(project_id=proj_ky)
            proj_pky = proj_details_arr[0]['id']
            # print(proj_pky)

            collaborators_arr = Collaborators.objects.all().values().order_by('id').filter(project_id=proj_pky, db_status='D')

            # print(collaborators_arr)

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

            page = request.GET.get('page', 1)
            paginator = Paginator(list(sample_ids_display.items()), 20)  # Show 10 items per page.

            # Correctly retrieve the page number from the request
            page_number = request.GET.get('page')
            page_obj = paginator.get_page(page_number)
            # print(paginator.num_pages)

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
            # Load data for table 1
            table_data = {
                'page_obj': page_obj,
                'customized_fld_nm_arr': customized_fld_nm_arr,
                'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values,
                'page_range': page_range
            }
            template_name = 'sample_details_template.html'  # The template used to render the table

            return JsonResponse({
            'html': render_to_string('sample_details_template.html', {'page_obj': page_obj, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values,'page_range': page_range, }),

            })

        elif table_type == 'Exp':
            # Load data for table 2
            experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id,user_id=userid,db_status='D')
            experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D').order_by('Experiment_ID')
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

            # print('Length: ',len(exp_field_ids_list_arr))#### If more than one type of headers are present in a study, prepare unique list of headers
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

            # print('Total Records: ',len(experiments_details_arr))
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

            page = request.GET.get('page', 1)
            paginatorexp = Paginator(list(exp_ids_display.items()), 20)  # Show 10 items per page.

            # Correctly retrieve the page number from the request
            page_numberexp = request.GET.get('page')
            page_objexp = paginatorexp.get_page(page_numberexp)
            print(paginatorexp.num_pages)

            # Get the total number of pages
            total_pagesexp = paginatorexp.num_pages

            # Determine the range of pages to display (1 to 10, or the range near the current page)
            if total_pagesexp > 10:
                if page_objexp.number <= 5:  # If current page is near the beginning
                    page_rangeexp = range(1, 11)
                elif page_objexp.number >= total_pagesexp - 5:  # If current page is near the end
                    page_rangeexp = range(total_pagesexp - 9, total_pagesexp + 1)
                else:  # If current page is in the middle
                    page_rangeexp = range(page_objexp.number - 4, page_objexp.number + 5)
            else:
                page_rangeexp = range(1, total_pagesexp + 1)

            table_data = {
                'page_objexp': page_objexp,
                'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr,
                'exp_ids_display': exp_ids_display,
                'page_rangeexp': page_rangeexp
            }
            template_name = 'experiment_details_template.html'  # The template used to render the table

            return JsonResponse({
            'html': render_to_string('experiment_details_template.html', {'page_objexp': page_objexp, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr,
            'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr,
            'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr,
            'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2,
            'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr,
            'page_rangeexp': page_rangeexp, }),

            })

        elif table_type == 'Img':


            sid = study_id


            stdy_credentials_arr = Study.objects.all().values().filter(study_id=study_id)
            # Fetch additional experiment details
            updated_images_status_arr = experiments_distinct_fields.objects.all().values(
                'Project_ID', 'Study_ID', 'Sample_ID', 'Experiment_ID', 'Experiment_ID_Display',
                'images_fnm_path', 'images_md_checksum', 'image_validation_status',
                'image_file_size', 'images_md_checksum_cal', 'user_id'
            ).filter(Study_ID=study_id)

            pid_final = updated_images_status_arr[0]['Project_ID']
            userid = updated_images_status_arr[0]['user_id']

            # Get FTP username
            ftp_username_qs = Profile.objects.all().values('ftp_username').filter(user_id=userid)
            ftp_user = ftp_username_qs[0]['ftp_username']

            # Construct the absolute path for the image
            img_file_path_abs = f'/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/'

            # Fetch experiments details for the study
            experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(
                Study_ID=study_id, user_id=userid, db_status='D'
            ).order_by('Experiment_ID')  # Ensure it's ordered
            # Load data for table 2
            # experiments_details_arr_2 = experiments_distinct_fields.objects.all().values().filter(Study_ID=study_id,user_id=userid,db_status='D')


            paginatorimage = Paginator(experiments_details_arr_2, 10)
            page_numberimage = request.GET.get('page', 1)  # Default to page 1 if not provided

            # Ensure the page number is an integer
            try:
                page_numberimage = int(page_numberimage)
            except (ValueError, TypeError):
                page_numberimage = 1  # Default to page 1 if invalid

            # Get the page object
            page_objimage = paginatorimage.get_page(page_numberimage)

            ########## Code for histopathology images tiff/tif to jpg conversion (Thumbnail)

            print(page_objimage)

            for item in page_objimage.object_list:
                print(item['images_fnm_path'])
                ffnm_pth = item['images_fnm_path']

                # Retrieve the file name
                file_name = os.path.basename(ffnm_pth)

                if file_name.endswith('.tif') or file_name.endswith('.tiff'):

                    file_name_without_extnsn = Path(file_name).stem

                    # Retrieve the file directory path
                    directory_path = os.path.dirname(ffnm_pth)

                    # Create path for converted images directory
                    directory_path_converted_img = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{directory_path}/ConvertedImages'

                    #print(directory_path,": ",file_name)
                    #print(directory_path_converted_img,": ",file_name)

                    # Create the directory if it doesn't exist
                    Path(directory_path_converted_img).mkdir(parents=True, exist_ok=True)

                    original_file_with_path = f'{BASE_DIR}/media/data/{ftp_user}/IBIA/{pid_final}/{sid}/{ffnm_pth}'
                    converted_file_with_path = f'{directory_path_converted_img}/{file_name_without_extnsn}.jpg'
                    print(original_file_with_path,converted_file_with_path)

                    if not os.path.exists(converted_file_with_path):
                        convert_tiff_to_jpg(original_file_with_path, converted_file_with_path)

            addibia=f'ibia'
            # Get total pages
            total_pagesimage = paginatorimage.num_pages

            # Determine the range of pages to display
            if total_pagesimage > 10:
                if page_objimage.number <= 5:  # If current page is near the beginning
                    page_rangeimage = range(1, 11)
                elif page_objimage.number >= total_pagesimage - 5:  # If current page is near the end
                    page_rangeimage = range(total_pagesimage - 9, total_pagesimage + 1)
                else:  # If current page is in the middle
                    page_rangeimage = range(page_objimage.number - 4, page_objimage.number + 5)
            else:
                page_rangeimage = range(1, total_pagesimage + 1)

            return JsonResponse({
                'html': render_to_string('image_details_template.html', {
                    'page_objimage': page_objimage,
                    'experiments_details_arr_2': experiments_details_arr_2,
                    'img_file_path_abs': img_file_path_abs,
                    'addibia':addibia,
                    'page_rangeimage': page_rangeimage,
                }),
            })



        # elif table_type == 'table3':
        #     # Load data for table 3
        #     table_data = load_table3_data()  # Replace with your actual data loading logic
        #     template_name = 'table3_template.html'  # The template used to render the table

        else:
            # Default case, if an unrecognized table type is provided
            table_data = None
            template_name = 'error_template.html'  # An error template in case of invalid table selection
            return JsonResponse({
            'html': render_to_string('error_template.html', None),

             })

    context = {
            'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr,
            'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values,
            'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr,
            'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr,
            'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr,
            'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2,
            'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr,
            'experiments_details_arr_2': experiments_details_arr_2, 'img_file_path_abs': img_file_path_abs
   , 'page_obj': page_obj,'page_range': page_range,'page_objexp':page_objexp,'page_rangeexp':page_rangeexp ,
   'page_objimage': page_objimage,'page_rangeimage': page_rangeimage, }
    return render (request, 'study_details_browse_l.html', context)
    # return render (request, 'study_details_browse.html', context)

def download_sample_details_table(request, study_id):
    userid = samples_distinct_fields.objects.filter(
        Study_ID=study_id, db_status='D'
    ).values_list('user_id', flat=True).first()

    sample_details_arr = samples_distinct_fields.objects.filter(
        Study_ID=study_id, user_id=userid, db_status='D'
    ).values('Sample_ID_Display', 'Sample_Type_ID', 'Field_ids_list', 'Field_values_list')

    sample_type_details_arr = samples_common_fields.objects.filter(
        Study_ID=study_id, user_id=userid, db_status='D'
    ).values('Sample_Type_ID', 'Sample_Type_ID_Display')

    sample_type_map = {
        x['Sample_Type_ID']: x['Sample_Type_ID_Display'] for x in sample_type_details_arr
    }

    master_fields = samples_master.objects.filter(
        db_status='D'
    ).values('Field_ID', 'Field_Name')

    field_name_map = {str(f['Field_ID']): f['Field_Name'] for f in master_fields}

    # Collect all unique field IDs
    all_field_ids = set()
    for s in sample_details_arr:
        all_field_ids.update(str(f) for f in s['Field_ids_list'].split('#'))

    field_ids = sorted(
        [fid for fid in all_field_ids if fid not in ['P', 'S', 'SMT']],
        key=lambda x: int(x)
    )

    # Create Excel workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Sample Table"

    # Header
    headers = ['Sample Type ID', 'Sample ID'] + [
        field_name_map.get(fid, f"Field_{fid}") for fid in field_ids
    ]
    ws.append(headers)

    # Rows
    for s in sample_details_arr:
        sample_id = s['Sample_ID_Display']
        sample_type_disp = sample_type_map.get(s['Sample_Type_ID'], "N/A")

        fld_ids = s['Field_ids_list'].split('#')
        fld_vals = s['Field_values_list'].split('#')
        fld_map = dict(zip(fld_ids, fld_vals))

        row = [sample_type_disp, sample_id] + [fld_map.get(fid, 'N/A') for fid in field_ids]
        ws.append(row)

    # Auto-size columns
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[column].width = max_length + 2

    # Write to in-memory buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    # Return HTTP response
    response = HttpResponse(
        #buffer.getvalue(),
        buffer.read(),
        #content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        content_type='application/ms-excel'
    )
    filename = f"Samples_{study_id}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    return response

def download_exp_details_table(request, study_id):


    # Get data for Excel generation
    experiments_details_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id, db_status='D')
    if not experiments_details_arr:
        return HttpResponse("No data found for the given study.")

    userid = experiments_details_arr[0].user_id

    experiments_type_details_arr = experiments_common_fields.objects.filter(Study_ID=study_id, user_id=userid, db_status='D')
    exp_typ_id_pk_disp_arr = {e.Experiment_Type_ID: e.Experiment_Type_ID_Display for e in experiments_type_details_arr}

    exp_field_ids_list_arr = experiments_distinct_fields.objects.filter(Study_ID=study_id, user_id=userid, db_status='D').values_list('Field_ids_list', flat=True).distinct()
    experiments_master_fld_id_nm = experiments_master.objects.filter(db_status='D').values('Field_ID', 'Field_Name')
    experiments_master_fld_id_nm_arr = {str(f['Field_ID']): f['Field_Name'] for f in experiments_master_fld_id_nm}

    # Get unique field list from all records
    unique_field_ids = set()
    for field_id_str in exp_field_ids_list_arr:
        unique_field_ids.update(filter(None, field_id_str.split("#")))
    # Exclude system fields
    excluded_ids = {'P', 'S', 'SM', 'SI', 'IFN', 'MD'}
    unique_field_ids = [fid for fid in unique_field_ids if fid not in excluded_ids]

    # Prepare field names in header
    field_headers = [(fid, experiments_master_fld_id_nm_arr.get(fid, f'Field_{fid}')) for fid in unique_field_ids]

    # Start Excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Experiment Table"

    # Header
    headers = ['Sample ID', 'Experiment Type ID', 'Experiment ID'] + [f[1] for f in field_headers]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # Rows
    for exp in experiments_details_arr:
        row = [
            exp.Sample_ID,
            exp_typ_id_pk_disp_arr.get(exp.Experiment_Type_ID_id, "N/A"),
            exp.Experiment_ID_Display
        ]

        # Extract field values
        field_ids = str(exp.Field_ids_list).split("#")
        field_vals = str(exp.Field_values_list).split("#")
        fld_map = dict(zip(field_ids, field_vals))

        for fid, _ in field_headers:
            row.append(fld_map.get(fid, 'N/A'))

        ws.append(row)

    # Adjust column widths
    for col_num, column_cells in enumerate(ws.columns, 1):
        length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
        ws.column_dimensions[get_column_letter(col_num)].width = length + 2

    # Prepare response
    response = HttpResponse(
        content_type='application/ms-excel'
    )
    filename = f"Experiments_{study_id}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response

def download_image_details_table(request, study_id):
    # Validate shared_id to prevent unauthorized access

    # Fetch related image data for the given study
    image_qs = experiments_distinct_fields.objects.filter(Study_ID=study_id).order_by('Experiment_ID')

    if not image_qs.exists():
        return HttpResponse("No image records found.", status=404)

    # Create workbook and worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Image Samples"

    # Define header
    headers = ['Experiment ID', 'Image File Path', 'Image Size (Bytes)', 'File Name']
    ws.append(headers)

    for obj in image_qs:
        experiment_id = obj.Experiment_ID_Display
        image_path = obj.images_fnm_path
        image_size = obj.image_file_size or ''
        filename = image_path.split('/')[-1] if image_path else ''

        ws.append([experiment_id, image_path, image_size, filename])

    # Auto-adjust column widths
    for col in ws.columns:
        max_length = max(len(str(cell.value)) if cell.value else 0 for cell in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = max_length + 2

    # Prepare HTTP response
    response = HttpResponse(
        content_type='application/ms-excel'
    )
    filename = f"Images_Metadata_{study_id}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    # Save Excel to response
    wb.save(response)
    return response

#### Feedback (without login)
## Added by AD

def _int_or_none(value):
    """Safely converts a value to an integer, or returns None if conversion fails."""
    if value is None:
        return None
    try:
        # You might want to handle an empty string as None as well
        if isinstance(value, str) and not value.strip():
            return None
        return int(value)
    except (TypeError, ValueError):
        return None

def verify_recaptcha(recaptcha_response, remote_ip=None):
    """Verify Google reCAPTCHA v2 response"""

    if not recaptcha_response:
        print("reCAPTCHA: no response token in POST")
        return False

    data = {
        'secret': settings.RECAPTCHA_PRIVATE_KEY,
        'response': recaptcha_response,
    }

    if remote_ip:
        data['remoteip'] = remote_ip

    try:
        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data=data,
            timeout=5
        )
        result = response.json()
        print("reCAPTCHA verify result:", result)  # <–– IMPORTANT
        # Example: {'success': False, 'error-codes': ['invalid-input-secret']}
        return result.get('success', False)
    except requests.RequestException as e:
        print("reCAPTCHA verification error:", e)
        return False


#@csrf_protect
@csrf_exempt
def anonymous_feedback(request):
    if request.method == 'POST':
        token = request.POST.get("g-recaptcha-response")
        remote_ip = request.META.get("REMOTE_ADDR")

        if not verify_recaptcha(token, remote_ip):
            return HttpResponseBadRequest("CAPTCHA failed — please try again.")

        used_features = ', '.join(request.POST.getlist('used[]'))
        used_other = request.POST.get('used_other', '')

        feedback_summary = f"""
        Name: {request.POST.get('name', 'N/A')}
        Affiliation: {request.POST.get('affiliation', 'N/A')}
        Used: {used_features}{' (' + used_other + ')' if used_other else ''}

        Ratings:
        - Data Accuracy: {request.POST.get('data_accuracy', 'N/A')}/5
        - Ease of Use: {request.POST.get('ease_of_use', 'N/A')}/5
        - Speed: {request.POST.get('speed', 'N/A')}/5
        - Clarity: {request.POST.get('clarity', 'N/A')}/5

        Issues: {request.POST.get('issues', 'N/A')}
        Improvement: {request.POST.get('improvement', 'N/A')}
        Recommend: {request.POST.get('recommend', 'N/A')}
        """

        fb = Feedback(
            institution_other='ANONYMOUS_WEB',
            user_role_other=f"Name: {request.POST.get('name', 'Anonymous')}",
            suggestions=feedback_summary,
            issues=request.POST.get('issues', ''),
            quality=_int_or_none(request.POST.get('data_accuracy') or '5'),
            search_browse=_int_or_none(request.POST.get('ease_of_use') or '5'),
            speed=_int_or_none(request.POST.get('speed') or '5'),
            nav=_int_or_none(request.POST.get('clarity') or '5'),
            overall=_int_or_none(request.POST.get('clarity') or '5'),
            ip_address=remote_ip,
            website=request.POST.get('website', ''),
        )
        fb.save()
        return redirect('anonymous_feedback_thanks')

    return render(request, 'anonymous_feedback.html', {
        'RECAPTCHA_SITE_KEY': settings.RECAPTCHA_SITE_KEY,
    })

#@csrf_protect
@csrf_exempt
def thanks(request):
    # adjust template path based on your structure
    return render(request, 'thanks.html')
    # or: return render(request, 'intro/thanks.html')
