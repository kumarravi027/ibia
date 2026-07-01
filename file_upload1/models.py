from django.db import models
#from users.models import Organization, Country
#from file_upload1.models import research_domain
#from .models import *
from django.core.exceptions import ValidationError

from django.db.models.deletion import PROTECT
from django.shortcuts import redirect
from django.urls import reverse
from django_extensions.db.models import TimeStampedModel
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _ #for making textchoices
# from upload.fields import DatalistCharField #for fields with a dropdown and a text area for entering free text
from django.db.models import Q
from django.contrib import admin
from django.dispatch import receiver
from django.core.cache import cache
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import datetime, timedelta, date
# Create your models here.

from django.contrib.postgres.search import SearchVectorField, SearchVector
from django.contrib.postgres.indexes import GinIndex

### Feedback (without login)
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django import forms
from django.core.exceptions import ValidationError
import os



class research_domain(models.Model):
    Research_Domain_ID = models.AutoField(primary_key=True)
    Research_Domain_Name = models.CharField(max_length=1500)
    db_status = models.CharField(max_length=250, default = "D")

class Project(models.Model):
    
    project_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
    user=models.ForeignKey(User, on_delete=PROTECT, default="") #will probably be Profile here(in the RLR website)
    Project_Title=models.CharField(max_length=200) #datalistcharfield, basically allows you to use <datalist> in this input field
    Thumnail_Image=models.FileField(verbose_name="Representative Image (supported image file formats are: jpg, png, jpeg, JPG, PNG, JPEG)",upload_to='thumbnail',null=True,blank=True,default="N/A")
    Description=models.CharField(verbose_name="Description (Maximum 300 words)",max_length=2000, default="")
    # publication=models.CharField(max_length=2000, blank=True,default="")
    associated_codes_repo=models.CharField(verbose_name="Associated Codes (URL only)", max_length=7000, default="", blank=True)
    funder=models.CharField(max_length=2000,blank=False,default="")
    grant_identifier=models.CharField(max_length=2000,blank=False,default="")
    ethics_statement=models.FileField(upload_to='ethics_statement', default = "N/A", blank=True)
    any_other_information=models.CharField(max_length=9500, default="N/A", blank=True)
    project_additional_files = models.FileField(verbose_name="Upload any other additional file",upload_to='project_additional_files',null=True,blank=True,default="N/A")
    acknowledgments=models.CharField(max_length=7500, blank=True, default="")
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D", null=True, blank=True)
    
    class Meta:
        ordering=['-created'] #to change the order in which the study objects appear in the dropdown 
    
    def __str__(self):
        return str(self.project_id)

    #get a desc from the model instance
    #get_desc is being used in the admin to see the study characteristics
    def get_desc(self):
        return f'{self.user.profile.organization.name}|{self.start_date.year}'
    
    def clean(self):
        super().clean()
       # self._validate_study_dates() #basically calling the validate functions in the clean method will ensure
       # self._validate_temp() #that they are run before the save() method
       # self._validate_light()
       # self._validate_humidity()
       
class imaging_types(models.Model):
    Imaging_Type_ID = models.AutoField(primary_key=True)
    Imaging_Type = models.CharField(max_length=1500)
    Domain_ID = models.IntegerField()
    Imaging_Type_Abbreviation = models.CharField(max_length=150, null=True)
    db_status = models.CharField(max_length=250, default = "D")

    def __str__(self):
        return str(self.Imaging_Type)

        
class Study(models.Model):
    MODALITY_SUBTYPE_CHOICES = [
        ('None', 'None'),
        ('Not Applicable', 'Not Applicable'),
        ('Diagnostic Radiology', 'Diagnostic Radiology'),
        ('Fluorescence Microscopy', 'Fluorescence Microscopy'),
        ('Interventional Radiology', 'Interventional Radiology'),
        ('Both Diagnostic and Interventional Radiology', 'Both Diagnostic and Interventional Radiology'),
        ('Diagnostic Pathology', 'Diagnostic Pathology'),
        ('Interventional Pathology', 'Interventional Pathology'),
        ('Both Diagnostic and Interventional Pathology', 'Both Diagnostic and Interventional Pathology'),
        ('Others', 'Others'),
    ]
           
    study_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
    user=models.ForeignKey(User, on_delete=PROTECT, null=True) #will probably be Profile here(in the RLR website)
    project=models.ForeignKey(Project, on_delete=models.PROTECT,verbose_name='Select Project') #many to one relationship with the MetaTrait
    title=models.CharField(max_length=1500, verbose_name='Study Title',default="") #datalistcharfield, basically allows you to use <datalist> in this input field
    summary=models.CharField(max_length=5500, default="")
    keywords=models.CharField(max_length=2000, default="")
    study_additional_files = models.FileField(upload_to='study_additional_files', default = "N/A")
    Imaging_Type_ID = models.ForeignKey(imaging_types, on_delete=models.CASCADE, verbose_name='Imaging_Type')
    modality_subtype = models.CharField(max_length=50,choices=MODALITY_SUBTYPE_CHOICES,default='None',verbose_name='Imaging Subtype')  # You can set the default choice here if needed
    participant=models.CharField(max_length=2000, default="",verbose_name='Number of Study Participants')
    release_date=models.DateField()
    licence_type=models.CharField(max_length=250, default="OA",verbose_name='Licence Type')
    reviewer_status = models.CharField(max_length=250, default = "NA")
    submitter_status = models.CharField(max_length=250, default = "NS")
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")
    remarks=models.CharField(max_length=2000, default="")
    no_images=models.CharField(max_length=150, default="")
    images_dir_size=models.CharField(max_length=950, default="")
    rembi_version = models.CharField(max_length=10,default="1.5", verbose_name="REMBI Version")
      
    class Meta:
        ordering=['-created'] #to change the order in which the study objects appear in the dropdown 

    def _validate_Release_Date(self):
        todaydate=datetime.today().date()
        validatedate=todaydate.replace(year=todaydate.year + 1)
        if self.release_date > validatedate:
            raise ValidationError("Release Date should not be greater then one year!")
    
    def __str__(self):
        return str(self.study_id)

    #get a desc from the model instance
    #get_desc is being used in the admin to see the study characteristics
    def get_desc(self):
        return f'{self.user.profile.organization.name}'
    
    def clean(self):
        super().clean()
        self._validate_Release_Date() #basically calling the validate functions in the clean method will ensure
       # self._validate_study_dates() #basically calling the validate functions in the clean method will ensure
       # self._validate_temp() #that they are run before the save() method
       # self._validate_light()
       # self._validate_humidity()  
             
class Collaborators(models.Model):

    class Title(models.TextChoices):
        Mr = 'Mr.', _('Mr.')
        Miss = 'Miss.', _('Miss.')
        Ms = 'Ms', _('Ms')
        Mrs = 'Mrs.', _('Mrs.')
        Dr = 'Dr.', _('Dr.')
        Prof = 'Prof.', _('Prof.')

    class Designation(models.TextChoices):
        PI = "Principal Investigator", _("Principal Investigator")
        CO_PI = "Co-Principal Investigator", _("Co-Principal Investigator")
        CO_I = "Co-Investigator", _("Co-Investigator")
        POSTDOC = "Postdoctoral Researcher", _("Postdoctoral Researcher")
        RESEARCHER = "Research Scholar", _("Research Scholar")
        UNSPECIFIED = "Unspecified", _("Unspecified")

    class Role(models.TextChoices):
        Author = 'Author', _('Author')
        Collaborator = 'Collaborator', _('Collaborator')

    project = models.ForeignKey(Project, on_delete=PROTECT, null=True, blank=True)
    title = models.CharField(max_length=30, choices=Title.choices, default="")
    first_name = models.CharField(max_length=150)
    middle_name = models.CharField(max_length=150, blank=True, default="")
    last_name = models.CharField(max_length=150)
    email = models.CharField(max_length=250)
    designation = models.CharField(
        max_length=30,
        choices=Designation.choices,
        default=Designation.PI
    )
    role = models.CharField(
        max_length=150,
        choices=Role.choices,
        default=Role.Author
    )
    organization_name = models.CharField(max_length=750, default="")
    orcid = models.CharField(max_length=255, blank=True, default="")
    url = models.URLField(max_length=500, blank=False, default="https://example.com")
    address = models.TextField(blank=True, default="")
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default="D", null=True, blank=True)

    def __str__(self):
        return str(self.first_name)
    
def validate_ris_file(value):
    ext = os.path.splitext(value.name)[1].lower()

    if ext != '.ris':
        raise ValidationError(
            "Only RIS files (.ris) are allowed."
        )

class Publication(models.Model):
    project = models.ForeignKey(Project, on_delete=models.PROTECT, null=True, blank=True)
    title = models.CharField(max_length=1000)
    authors = models.TextField(blank=True,default="")
    doi = models.CharField(max_length=500, blank=True,default="")
    year = models.PositiveIntegerField(null=True, blank=True)
    # publication_file = models.FileField(upload_to='publications/',blank=True,null=True)
    pubmed_id = models.CharField(max_length=100,blank=True,null=True)
    citations = models.FileField(upload_to='citations/',validators=[validate_ris_file],blank=True,null=True,help_text='Upload citation file in RIS format')
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
class Link(models.Model):
    project = models.ForeignKey(Project,on_delete=models.PROTECT,null=True,blank=True)
    link_url = models.URLField(max_length=2000,verbose_name="Link URL")
    link_type = models.CharField(max_length=255,blank=True,default="",verbose_name="Link Type")
    link_description = models.TextField(blank=True,default="",verbose_name="Link Description")
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.link_url

class Experiment(models.Model):
    # class FileFormat(models.TextChoices):
    #     DCM = 'DCM', _('DCM')
    #     PNG = ' PNG', _(' PNG')
    #     JPEG= 'JPEG', _('JPEG')
    #     GIF= 'GIF', _('GIF')
    #     TIFF= 'TIFF',_('TIFF')
    
       
    experiment_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
    user=models.ForeignKey(User, on_delete=PROTECT,default="") #will probably be Profile here(in the RLR website)
    #sample=models.ForeignKey(Sample, on_delete=models.PROTECT) #many to one relationship with the MetaTrait
    title=models.CharField(max_length=200) #datalistcharfield, basically allows you to use <datalist> in this input field
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")
    #file_format=models.CharField(max_length=30, choices=FileFormat.choices)
   
    
    class Meta:
        ordering=['-created'] #to change the order in which the study objects appear in the dropdown 
    
    def __str__(self):
        return str(self.experiment_id)

    #get a desc from the model instance
    #get_desc is being used in the admin to see the study characteristics
    def get_desc(self):
        return f'{self.user.profile}'
    
    def clean(self):
        super().clean()
       # self._validate_study_dates() #basically calling the validate functions in the clean method will ensure
       # self._validate_temp() #that they are run before the save() method
       # self._validate_light()
       # self._validate_humidity()        
          
class Observation(models.Model):
    experiment=models.ForeignKey(Experiment, on_delete=PROTECT)
    image_name=models.CharField(max_length=50)
    web_document=models.FileField(upload_to='documents/',null=True,blank=True) #is uploaded to media_root/documents | this will be processed and saved in the observation table
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")
    # accession=models.CharField(max_length=50)
    # trait=models.CharField(max_length=50)
    # biological_replicate=models.CharField(max_length=4)
    # technical_replicate=models.CharField(max_length=4)
    # value=models.DecimalField(max_digits=1000,decimal_places=4,null=True,blank=True) #field for storing the actual value of the phenotypic trait

    def __str__(self):
        return str(self.experiment)+"_"+str(self.experiment.user.profile.first_name)+"_"+str(self.id)


# Work start for Dr. Arun Sharma
#-------------------------------------------
class ibia_form_element_types(models.Model):
      Form_Element_ID = models.AutoField(primary_key=True)
      Form_Element_Type = models.CharField(max_length=50)
      db_status = models.CharField(max_length=250, default = "D")

class imaging_sub_types(models.Model):
    Imaging_Sub_Type_ID = models.AutoField(primary_key=True)
    Imaging_Sub_Type = models.CharField(max_length=1500)
    Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE)
    db_status = models.CharField(max_length=250, default = "D")

class samples_common_fields(models.Model):
    Project_ID = models.CharField(max_length=50)
    Study_ID = models.CharField(max_length=50)
    Sample_Type_ID = models.BigAutoField(primary_key=True)
    Sample_Type_ID_Display = models.CharField(max_length=50)
    Organism_Name = models.CharField(max_length=750)
    Taxon_ID = models.CharField(max_length=50)
    Source_Organ = models.CharField(max_length=450)
    Laterality = models.CharField(max_length=250)
    Source_Tissue = models.CharField(max_length=750)
    Source_Cell = models.CharField(max_length=750)
    Cell_Organelle = models.CharField(max_length=650)
    #Number_of_Images = models.IntegerField()
    user = models.ForeignKey(User, on_delete=PROTECT) 
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['Project_ID', 'Study_ID', 'Organism_Name', 'Taxon_ID', 'Source_Organ', 'Laterality', 'Source_Tissue', 'Source_Cell', 'Cell_Organelle'], name='unique_sample_types')
        ]

class experiments_common_fields(models.Model):
    Project_ID = models.CharField(max_length=50)
    Study_ID = models.CharField(max_length=50)
    Experiment_Type_ID = models.BigAutoField(primary_key=True)
    Experiment_Type_ID_Display = models.CharField(max_length=50, null=True)    
    experimental_design = models.TextField(max_length=7500, null=True)
    images_annotations_desc = models.TextField(max_length=7500, null=True) 
    instrument_name = models.CharField(max_length=950)
    instrument_type = models.CharField(max_length=950, null=True)
    instrument_manufacturer = models.CharField(max_length=950)
    instrument_model = models.CharField(max_length=950)             
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")

    #class Meta:
     #   constraints = [
      #      models.UniqueConstraint(fields=['Project_ID', 'Study_ID', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_type', 'instrument_manufacturer', 'instrument_model'], name='unique_experiment_types')
       # ]
'''
    # Adding a SearchVectorField for full-text search
    search_vector = SearchVectorField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['Project_ID', 'Study_ID', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_type', 'instrument_manufacturer', 'instrument_model'], name='unique_experiment_types')
        ]
        indexes = [
            GinIndex(fields=['search_vector']),  # Adding a GIN index for full-text search
        ]

    def save(self, *args, **kwargs):
        # Create the combined search vector from multiple fields
        self.search_vector = (
            SearchVector('Project_ID') +
            SearchVector('Study_ID') +
            SearchVector('experimental_design') +
            SearchVector('images_annotations_desc') +
            SearchVector('instrument_name') +
            SearchVector('instrument_type') +
            SearchVector('instrument_manufacturer') +
            SearchVector('instrument_model')
        )
        super().save(*args, **kwargs)
'''
class sample_excel_template_file_record(models.Model):
   excel_id = models.AutoField(primary_key=True)      
   field_ids = models.CharField(max_length=75000, null=False)
   fields_info_lvl = models.CharField(max_length=1500, null=False)
   fields_mandate_status = models.CharField(max_length=1500, null=False)
   fields_header_nms = models.TextField(max_length=175000, null=False)
   Sample_Type_ID_Display = models.ForeignKey(samples_common_fields, on_delete=PROTECT, null=False)
   num_excel_rows = models.CharField(max_length=350, null=False)
   excel_template_file_nm = models.CharField(max_length=9500, null=False)
   study_id = models.CharField(max_length=250, null=False)
   user = models.ForeignKey(User, on_delete=PROTECT, null=False) 
   created = models.DateTimeField(auto_now_add=True)
   modified = models.DateTimeField(auto_now=True)
   db_status = models.CharField(max_length=250, default = "D")

class exp_excel_template_file_record(models.Model):
   exp_excel_id = models.AutoField(primary_key=True)      
   exp_fields_ids = models.CharField(max_length=75000, null=False)
   exp_fields_info_lvl = models.CharField(max_length=1500, null=False)
   exp_fields_mandate_status = models.CharField(max_length=1500, null=False)
   exp_fields_header_nms = models.TextField(max_length=175000, null=False)
   Experiment_Type_ID_Display = models.ForeignKey(experiments_common_fields, on_delete=PROTECT, null=False)
   img_type = models.CharField(max_length=50, null=False)
   excel_template_file_nm = models.CharField(max_length=9500, null=False)
   study_id = models.CharField(max_length=250, null=False)
   upload_status = models.CharField(max_length=250, default = "Generated")
   user = models.ForeignKey(User, on_delete=PROTECT, null=False) 
   created = models.DateTimeField(auto_now_add=True)
   modified = models.DateTimeField(auto_now=True)
   db_status = models.CharField(max_length=250, default = "D")

class samples_distinct_fields(models.Model):
    Project_ID = models.CharField(max_length=50)
    Study_ID = models.CharField(max_length=50)
    Sample_Type_ID = models.ForeignKey(samples_common_fields, null=True, on_delete=models.CASCADE)
    Sample_Identifier = models.CharField(max_length=250)
    Sample_ID = models.BigAutoField(primary_key=True)
    Sample_ID_Display = models.CharField(max_length=50)
    Field_ids_list = models.TextField(max_length=35000, null=True)
    Field_values_list = models.TextField(max_length=50000, null=True)
    Field_info_level = models.TextField(max_length=35000, null=True)
    Field_mandat_status = models.TextField(max_length=35000, null=True)
    exp_excel_id = models.ForeignKey(exp_excel_template_file_record, null=True, on_delete=models.CASCADE)
    exp_update_status = models.CharField(max_length=50, default = "NI")
    sample_template_excel_id = models.ForeignKey(sample_excel_template_file_record, null=True, on_delete=models.CASCADE)
    sample_update_status = models.CharField(max_length=50, default = "I")
    user = models.ForeignKey(User, on_delete=PROTECT) 
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")

    class Meta:  
        db_table = "samples_distinct_fields"

class samples_master(models.Model):
      Field_ID = models.AutoField(primary_key=True)
      Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE)
      Form_Element_ID = models.ForeignKey(ibia_form_element_types, null=True, on_delete=models.CASCADE)
      Field_Name = models.CharField(max_length=3500, null=True)
      Information_Level = models.IntegerField()
      Mandatory_Status = models.IntegerField()
      remarks = models.CharField(max_length=2500, null=True)
      created = models.DateTimeField(auto_now_add=True)
      modified = models.DateTimeField(auto_now=True)
      db_status = models.CharField(max_length=250, default = "D")

class excel_file_upload_download(models.Model):
   study_id = models.CharField(max_length=250, null=False)
   sample_type_id = models.CharField(max_length=50, null=True)
   excel_file_nm = models.CharField(max_length=12500, null=False)
   file_status = models.CharField(max_length=250, null=False)
   file_type=models.CharField(max_length=250, null=False)
   file_path=models.CharField(max_length=250, null=False)
   user = models.ForeignKey(User, on_delete=PROTECT, null=False) 
   created = models.DateTimeField(auto_now_add=True)
   modified = models.DateTimeField(auto_now=True)
   db_status = models.CharField(max_length=250, default = "D")

class experiments_master(models.Model):
      Field_ID = models.AutoField(primary_key=True)      
      Field_Name = models.CharField(max_length=3500, null=True)
      Information_Level = models.IntegerField()
      Mandatory_Status = models.IntegerField()
      Form_Element_ID = models.ForeignKey(ibia_form_element_types, null=True, on_delete=models.CASCADE)
      Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE)
      remarks = models.CharField(max_length=2500, null=True)
      created = models.DateTimeField(auto_now_add=True)
      modified = models.DateTimeField(auto_now=True)
      db_status = models.CharField(max_length=250, default = "D")
      
class experiments_distinct_fields(models.Model):
    Project_ID = models.CharField(max_length=50)
    Study_ID = models.CharField(max_length=50)
    Sample_ID = models.CharField(max_length=50)
    Experiment_ID = models.BigAutoField(primary_key=True)
    Experiment_ID_Display = models.CharField(max_length=50, null=True)    
    Experiment_Type_ID = models.ForeignKey(experiments_common_fields, on_delete=models.CASCADE)
    Sample_Identifier = models.CharField(max_length=250, null=True)
    images_fnm_path = models.TextField(max_length=1500, null=True)
    images_md_checksum = models.TextField(max_length=1500, null=True) 
    Field_ids_list = models.TextField(max_length=3500, null=True)
    Field_values_list = models.TextField(max_length=50000, null=True)
    Field_info_level = models.TextField(max_length=3500, null=True)
    Field_mandat_status = models.TextField(max_length=3500, null=True)
    images_md_checksum_cal = models.TextField(max_length=1500, null=True) 
    image_file_size = models.TextField(max_length=1500, null=True) 
    image_validation_status = models.CharField(max_length=50, default = "Unmapped")             
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")

    class Meta:  
        db_table = "experiments_distinct_fields"

class users_ftp_acc_info(models.Model):
    sr_no = models.AutoField(primary_key=True)
    host_name = models.CharField(max_length=250, null=True)
    username = models.CharField(max_length=250, null=True)
    password = models.CharField(max_length=250, null=True)
    upload_location = models.CharField(max_length=250, null=True)
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")

class AdminMasterTable(models.Model):
    
    class Type(models.TextChoices):
        Sample= 'Sample',_('Sample')
        Experiment= 'Experiment',_('Experiment')
    
    class Status(models.TextChoices):
        Pending= 'Pending',_('Pending')
        Approved= 'Approved',_('Approved')
        Discarded= 'Discarded',_('Discarded')

    Imaging_Type_ID = models.ForeignKey(imaging_types, on_delete=models.CASCADE, verbose_name='Select Imaging Type')
    Type=models.CharField(verbose_name="Select Metadata Category",max_length=100, choices=Type.choices,default=Type.Sample)
    Name=models.CharField(verbose_name="Metadata Field Name", max_length=200, blank=False)
    Information_Level = models.IntegerField(default=1)
    Mandatory_Status = models.IntegerField(default=2)
    Form_Element_ID = models.IntegerField(default=1)
    user=models.ForeignKey(User, on_delete=PROTECT) #will probably be Profile here(in the RLR website)
    status=models.CharField(max_length=100, choices=Status.choices,default=Status.Pending)
    db_status = models.CharField(max_length=250, default = "D")
    excel_file=models.FileField(upload_to='Master_Sample_Exp/',null=True,blank=True,default="")
    excel_filename=models.CharField(max_length=200,blank=True)
    remarks=models.CharField(max_length=2500,blank=True)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return str(self.Name)

class InstrumentType(models.Model):

    class Status(models.TextChoices):
        Pending= 'Pending',_('Pending')
        Approved= 'Approved',_('Approved')
        Discarded= 'Discarded',_('Discarded')
    
    Imaging_Type_ID = models.ForeignKey(imaging_types, on_delete=models.CASCADE, verbose_name='Select Imaging Type')
    Equipment_Name=models.CharField(verbose_name="Instrument Name", max_length=200, blank=False)
    Equipment_Type=models.CharField(verbose_name="Instrument Type", max_length=200, blank=False)
    Manufacturer=models.CharField(verbose_name="Instrument Manufacturer", max_length=200, blank=False)
    Model=models.CharField(verbose_name="Instrument Model", max_length=200, blank=False)
    status=models.CharField(max_length=100, choices=Status.choices,default=Status.Pending)
    user=models.ForeignKey(User, on_delete=PROTECT, null=True)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    Instrument_file=models.FileField(upload_to='Master_Instrument/',null=True,blank=True,default="NA")
    Instrument_filename=models.CharField(max_length=200,blank=True)
    remarks=models.CharField(max_length=2500,blank=True)
    db_status = models.CharField(max_length=250, default = "D")
    
    def __str__(self):
        return str(self.Equipment_Name)

class data_access_request(models.Model):
    data_access_request_id = models.BigAutoField(primary_key=True)
    project_id = models.ForeignKey(Project, verbose_name="Project ID: ", on_delete=PROTECT)
    study_id = models.ForeignKey(Study, verbose_name="Study ID: ", on_delete=PROTECT)
    data_files_required = models.TextField(verbose_name="Data files required: ", max_length=65000, blank=True)
    other_researchers_benefit = models.TextField(verbose_name="How will other researchers benefit if this dataset is shared with you? ", max_length=95000, blank=True)
    project_title = models.TextField(verbose_name="Project Title: ", max_length=920, blank=False)
    keywords = models.TextField(verbose_name="Keywords that best summarize your proposed research project (up to 6): ", max_length=620, blank=False)
    res_quest_desc = models.TextField(verbose_name="Description of research question (250 words): ", max_length=2920, blank=False)
    background_current_stat = models.TextField(verbose_name="Background and current status of the research (500 words): ", max_length=95000, blank=True)
    methodology_desc = models.TextField(verbose_name="Description of the methodology to be adopted (500 words): ", max_length=6920, blank=False)
    expected_outcomes = models.TextField(verbose_name="Expected outcomes (250 words): ", max_length=2920, blank=False)
    social_impact = models.TextField(verbose_name="Social impact of the proposed work (250 words): ", max_length=2920, blank=False)
    new_data_fields_gen = models.TextField(verbose_name="Will the research project result in the generation of any new data fields derived from existing datasets? (300 words): ", max_length=2920, blank=False)
    est_proj_dur = models.TextField(verbose_name="Estimated duration of your project, in months (maximum being 3 years): ", max_length=2920, blank=False)
    exp_quantitative_outcomes = models.TextField(verbose_name="Expected quantitative outcomes (publications, patents, technology transfer, etc.): ", max_length=9920, blank=False)
    dac_decision = models.CharField(verbose_name="Data Access Committee (DAC) decision: ", max_length=200, default='NA')
    dac_remarks = models.TextField(verbose_name="Data Access Committee (DAC) remarks: ", max_length=16200, default='NA')
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")

    class Meta:  
        db_table = "data_access_request"
        
class Visit(TimeStampedModel):
    ip_address = models.CharField(max_length=50, unique=True)  # Ensure uniqueness

    count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.ip_address}: {self.count}"


class DownloadCount(TimeStampedModel):
    ip_address = models.CharField(max_length=50)
    study =  models.CharField(max_length=250) 
    download_count = models.PositiveIntegerField(default=0)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    countryCode=models.CharField(max_length=200,blank=True,null=True)
    country=models.CharField(max_length=200,blank=True,null=True)

    class Meta:
        unique_together = ('ip_address', 'study')  # Ensure uniqueness of ip_address and study

    def __str__(self):
        return f"{self.ip_address} - {self.study}"

class share_data(models.Model):
    Study_ID = models.CharField(max_length=50)
    images_url_string = models.CharField(max_length=250)
    record_url_string = models.CharField(max_length=250)
    user = models.ForeignKey(User, on_delete=PROTECT, null=True)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")
    user_status=models.CharField(max_length=250, default = "A")


class ActiveURl_IP_Perday(models.Model):
    share_data_id = models.CharField(max_length=20)
    ip_address = models.CharField(max_length=50)
    study =  models.CharField(max_length=250)
    download_count = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)
    db_status = models.CharField(max_length=250, default = "D")
    action_call=  models.CharField(max_length=250)


class Backup_ActiveURl_IP_Perday(models.Model):
    ActiveURl_IP_Perday_id = models.CharField(max_length=20)
    share_data_id =  models.CharField(max_length=20)
    ip_address = models.CharField(max_length=50)
    study =  models.CharField(max_length=250)
    download_count = models.PositiveIntegerField(default=0)
    created = models.DateTimeField()
    modified = models.DateTimeField()
    db_status = models.CharField(max_length=250, default = "D")
    action_call=  models.CharField(max_length=250)

class StudyViewsCount(TimeStampedModel):
    ip_address = models.CharField(max_length=50)
    study =  models.CharField(max_length=250) 
    view_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('ip_address', 'study')  # Ensure uniqueness of ip_address and study

    def __str__(self):
        return f"{self.ip_address} - {self.study}"

YES_NO = (('Yes', 'Yes'), ('No', 'No'))
DISCOVERY_CHOICES = (
    ('Colleague','Colleague'),
    ('Conference','Conference'),
    ('Publication','Publication'),
    ('Web search','Web search'),
    ('Email','Email'),
    ('Social media','Social media'),
    ('Other','Other'),
)
USAGE_CHOICES = (
    ('First time','First time'),
    ('Occasionally','Occasionally'),
    ('Monthly','Monthly'),
    ('Weekly','Weekly'),
    ('Daily','Daily'),
)
DATA_REUSE = (
    ('No','No'),
    ('Yes — in a publication','Yes — in a publication'),
    ('Yes — in a project/proposal','Yes — in a project/proposal'),
    ('Yes — internal analysis','Yes — internal analysis'),
)

class Feedback(models.Model):
    # meta
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    # About user/org
    institution_select = models.CharField(max_length=120, blank=True)
    institution_other = models.CharField(max_length=200, blank=True)
    user_role = models.CharField(max_length=120, blank=True)
    user_role_other = models.CharField(max_length=200, blank=True)

    # Discovery + usage
    discovery = models.CharField(max_length=40, choices=DISCOVERY_CHOICES, blank=True, db_index=True)
    discovery_other = models.CharField(max_length=200, blank=True)
    usage_frequency = models.CharField(max_length=32, choices=USAGE_CHOICES, blank=True)

    # Ratings (1–5)
    nav = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    speed = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    quality = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    search_browse = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    overall = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])

    # Registered-only fields
    submission_ease = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    guideline_clarity = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    template_easy = models.CharField(max_length=3, choices=YES_NO, blank=True)
    template_feedback = models.TextField(blank=True)
    submission_confirmed = models.CharField(max_length=3, choices=YES_NO, blank=True)
    support_wanted = models.TextField(blank=True)
    willing_again = models.CharField(max_length=3, choices=YES_NO, blank=True)
    data_reuse = models.CharField(max_length=40, choices=DATA_REUSE, blank=True)

    # Free-text
    most_useful = models.TextField(blank=True)
    issues = models.TextField(blank=True)
    suggestions = models.TextField(blank=True)
    new_features = models.TextField(blank=True)
    impact = models.TextField(blank=True)

    # Contact + honeypot
    contact_email = models.EmailField(blank=True)
    website = models.CharField(max_length=150, blank=True)  # honeypot

    # CORRECT IP FIELD — Safe, scalable, and production-ready
    ip_address = models.GenericIPAddressField(
        protocol='both',
        unpack_ipv4=True,
        null=True,
        blank=True,
        db_index=True
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Feedback"

    def __str__(self):
        who = self.user.username if self.user else f"Anonymous ({self.ip_address})"
        return f"Feedback #{self.pk} – {who} – {self.created_at.strftime('%Y-%m-%d')}"
