from django.shortcuts import render, redirect
from django.views.generic import ListView
from django.views import View
from file_upload1.models import Project, Study, Collaborators, samples_common_fields, experiments_common_fields, research_domain, data_access_request, experiments_distinct_fields, samples_distinct_fields, samples_master, imaging_types, experiments_master,Visit,DownloadCount,share_data,ActiveURl_IP_Perday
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
from django.db.models import Sum
from django.http.response import JsonResponse
from django.utils import timezone
from django.contrib import messages
from django.db import transaction, IntegrityError, DatabaseError
from django.core.exceptions import ObjectDoesNotExist
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.http import HttpResponseForbidden

from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils.http import urlsafe_base64_decode

import PIL
from PIL import Image

import cv2

from datetime import datetime


# Create your views here.
from django.http import HttpResponse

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
# @method_decorator(cache_page(60*60), name='dispatch') # Caching
#class dashboard(LoginRequiredMixin, View):    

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
        samples_cnt  = samples_distinct_fields.objects.all().values().filter(db_status='D',Study_ID__in=stdy_cnt)
        exp_cnt  = experiments_distinct_fields.objects.all().values().filter(db_status='D',Study_ID__in=stdy_cnt)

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

        total_count = Visit.objects.aggregate(total_count=Sum('count'))['total_count']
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
    'title',
    'summary',
    'licence_type',
    'release_date',
    'id',  # Assuming 'id' is the primary key field of the Study model
    'user__profile__organization__name',
    'user__profile__ftp_username'
).filter(db_status='D', submitter_status='S', reviewer_status='A').distinct().order_by('id')

        for rec in observation_list:
            data_path_arr = '/IBIA/'+rec['user__profile__ftp_username']+'/IBIA/'+rec['project__project_id']+'/'+rec['study_id']+'/'

   
        print(observation_list.query)

    
     
        counttotal=observation_list.count()
        # paginator = Paginator(observation_list, counttotal) # Show 25 contacts per page.
        # page_number = request.GET.get('page')
        # page_obj = paginator.get_page(page_number)
        
        return render(request, 'studybrowse.html', {           
            'observation_list':observation_list,
            'counttotal':counttotal,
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

    collaborators_arr = Collaborators.objects.all().values().filter(project_id=proj_pky).order_by('id')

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
    return render (request, 'study_details_browse.html', context)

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

    collaborators_arr = Collaborators.objects.all().values().order_by('id').filter(project_id=proj_pky)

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
    return render (request, 'study_details_print.html', context)
    
def increment_download_count(request, study_id):
    # Get the user's IP address (consider the proxy headers if necessary)
    ip_address = request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')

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

    collaborators_arr = Collaborators.objects.all().values().filter(project_id=proj_pky).order_by('id')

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
            'url_str': url_str,'pro_id_stud_id_arr': pro_id_stud_id_arr, 'sample_details_arr': sample_details_arr, 'num_sample_rec_arr': num_sample_rec_arr, 'customized_fld_nm_arr': customized_fld_nm_arr, 'sample_ids_with_fld_codes_values': sample_ids_with_fld_codes_values, 'sample_ids_display': sample_ids_display, 'pro_id_stud_id_arr': pro_id_stud_id_arr, 'experiments_details_arr': experiments_details_arr, 'exp_num_sample_rec_arr': exp_num_sample_rec_arr, 'exp_customized_fld_nm_arr': exp_customized_fld_nm_arr, 'exp_ids_with_fld_codes_values': exp_ids_with_fld_codes_values, 'exp_ids_display': exp_ids_display, 'sample_commons_arr': sample_type_details_arr, 'experiments_common_arr': experiments_type_details_arr, 'exp_typ_id_pk_disp_arr': exp_typ_id_pk_disp_arr, 'exp_ids_display_2': exp_ids_display_2, 'proj_details_arr': proj_details_arr, 'collaborators_arr': collaborators_arr, 'stdy_details_arr': stdy_details_arr, 'img_typ_arr': img_typ_arr, 'experiments_details_arr_2': experiments_details_arr_2, 'img_file_path_abs': img_file_path_abs
    }
    return render (request, 'study_details_url.html', context)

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
    )

    page = request.GET.get('page', 1)
    paginator = Paginator(experiments_details_arr_2, 20)  # Show 20 items per page.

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
        'page_obj':page_obj,
        'page_range':page_range,
        'url_str': url_str,
        'experiments_details_arr_2': experiments_details_arr_2,
        'img_file_path_abs': img_file_path_abs
    }

    # Render the template
    return render(request, 'img_details_url.html', context)
