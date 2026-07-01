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
#from upload.fields import DatalistCharField #for fields with a dropdown and a text area for entering free text
from django.db.models import Q
from django.contrib import admin
from django.dispatch import receiver
from django.core.cache import cache
from django.db.models.signals import post_save
from django.dispatch import receiver
# Create your models here.

class research_domain(models.Model):
    Research_Domain_ID = models.AutoField(primary_key=True)
    Research_Domain_Name = models.CharField(max_length=1500)

class Project(TimeStampedModel):
    
    project_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
    user=models.ForeignKey(User, on_delete=PROTECT, default="") #will probably be Profile here(in the RLR website)
    #meta_trait=models.ForeignKey(MetaTrait, verbose_name=_("Meta Trait"), on_delete=models.PROTECT) #many to one relationship with the MetaTrait
    Project_Title=models.CharField(max_length=200) #datalistcharfield, basically allows you to use <datalist> in this input field
    Thumnail_Image=models.FileField(upload_to='thumbnail',null=True,blank=True)
    #description=models.CharField(max_length=2000, blank=True,default="")
    Description=models.CharField(max_length=2000, default="")
    #Research_Domain=models.ForeignKey(research_domain, blank=True, default="", on_delete=models.CASCADE, verbose_name='Research Domain / Area')
    publication=models.CharField(max_length=2000, blank=True,default="")
    #experimental_design=models.CharField(max_length=1500,blank=False,null=False)
    #start_date=models.DateField()
    #end_date=models.DateField() #add conditions to check if end_date is > start_date
    #location=models.CharField(max_length=50,blank=False, default="")
    
    #growth_facility=DatalistCharField(max_length=20, datalist=GrowthFacilityType.choices)
    #light_unit=models.CharField(max_length=20,choices=LightUnit.choices,blank=True,null=True,default=LightUnit.LUX)
    funder=models.CharField(max_length=100,blank=True,default="")
    grant_identifier=models.CharField(max_length=100,blank=True,default="")
    ethics_statement=models.FileField(upload_to='ethics_statement',null=True,blank=True)
    #data_type=models.CharField(max_length=20,choices=DataType.choices,default=DataType.PHENOTYPIC)
    #competing_interest=models.CharField(max_length=200,blank=True,default="")
    #acknowledgements=models.CharField(max_length=200,blank=True,default="")
    additional_information=models.CharField(max_length=1000, blank=True, default="")
    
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
        
class Study(TimeStampedModel):
    MODALITY_SUBTYPE_CHOICES = [
        ('None', 'None'),
        ('Microscopy', 'Microscopy'),
        ('Diagnostic_Radiology', 'Diagnostic Radiology'),
        ('Interventional_Radiology', 'Interventional Radiology'),
        ('Both_Diagnostic_and_Interventional_Radiology', 'Both Diagnostic and Interventional Radiology'),
        ('Others', 'Others'),
    ]
           
    study_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
    user=models.ForeignKey(User, on_delete=PROTECT, null=True) #will probably be Profile here(in the RLR website)
    project=models.ForeignKey(Project, on_delete=models.PROTECT,verbose_name='Select Project') #many to one relationship with the MetaTrait
    title=models.CharField(max_length=200, verbose_name='Study Title',default="") #datalistcharfield, basically allows you to use <datalist> in this input field
    summary=models.CharField(max_length=2000, default="")
    keywords=models.CharField(max_length=2000, default="")
    Imaging_Type_ID = models.ForeignKey(imaging_types, on_delete=models.CASCADE, verbose_name='Imaging_Type')
    modality_subtype = models.CharField(max_length=50,choices=MODALITY_SUBTYPE_CHOICES,default='None',verbose_name='Imaging Subtype')  # You can set the default choice here if needed
    #modality_subtype=models.CharField(max_length=2000, default="")
    #instrument_imaging_study=models.CharField(max_length=200)
    #instrument_manufacturer=models.CharField(max_length=200)
    #instrument_model=models.CharField(max_length=200)
    participant=models.CharField(max_length=2000, default="",verbose_name='Number of Study Participants')
    release_date=models.DateField(blank=True, null=True)
    #perform_imaging_procedure=models.CharField(max_length=30, choices=PerformImaging.choices)
      
    class Meta:
        ordering=['-created'] #to change the order in which the study objects appear in the dropdown 
    
    def __str__(self):
        return str(self.study_id)

    #get a desc from the model instance
    #get_desc is being used in the admin to see the study characteristics
    def get_desc(self):
        return f'{self.user.profile.organization.name}'
    
    def clean(self):
        super().clean()
       # self._validate_study_dates() #basically calling the validate functions in the clean method will ensure
       # self._validate_temp() #that they are run before the save() method
       # self._validate_light()
       # self._validate_humidity()  
             
class Treatment(TimeStampedModel):
    class Title(models.TextChoices):
        Mr = 'Mr.', _('Mr.')
        Miss = 'Miss.', _('Miss.')
        Ms= 'Ms', _('Ms')
        Mrs = 'Mrs.', _('Mrs.')
        Dr = 'Dr.', _('Dr.')
        Prof= 'Prof.', _('Prof.')
        
    class Designation(models.TextChoices):
        UNSPECIFIED = "unspecified", _("Unspecified")  #value,label
        RESEARCHER = "research_scholar", _("Research Scholar")
        POSTDOC = "postdoctoral_researcher", _("Postdoctoral Researcher")
        PI="principal_investigator",_("Principal Investigator")
        CO_PI="co_principal_investigator",_("Co-Principal Investigator")
        SCI="scientist",_("Scientist")
    project=models.ForeignKey(Project, on_delete=PROTECT,null=True, blank=True)
    title=models.CharField(max_length=30, choices=Title.choices,default="")
    first_name=models.CharField(max_length=10) 
    middle_name=models.CharField(max_length=10,blank=True,default="") 
    last_name=models.CharField(max_length=10,blank=True,default="") 
    email=models.CharField(max_length=50,default="",blank=True)
    #organization = models.ForeignKey(Organization, default=1, on_delete=models.PROTECT)
    designation=models.CharField(max_length=30, choices=Designation.choices, default=Designation.UNSPECIFIED)
    #treatment_developmental_stage=models.ForeignKey(GrowthStage, on_delete=PROTECT, help_text="Example:fruit development stage", blank=True,default="")

    # def clean(self):
    #     #validates the form, if there is a treatment type of biotic/abiotic some of the fields need to be filled, otherwise they can remain empty
    #     super().clean()
    #     if ((self.first_name=="") or (self.treatment_developmental_stage is None
    #     ) or (self.treatment_value=="")) and (self.treatment_type!="none"):
    #         raise ValidationError(_('Treatment name, value and developmental stage needs to be filled in there is a biotic or an abiotic treatment'))

    
    def __str__(self):
        return str(self.first_name)

#for Single Entry Submission   
#-------------------------------------------
# class Sample(TimeStampedModel):
#     class Category(models.TextChoices):
#         Diagnostic = 'Diagnostic', _('Diagnostic')
#         Treatment = 'Treatment', _('Treatment')
#         Prognostic= 'Prognostic', _('Prognostic')
#         Others= 'Others', _('Others')
        
#     class MethodUsed(models.TextChoices):
#         #None = 'None', _('None')
#         Tissue_Biopsy = 'Tissue Biopsy', _('Tissue Biopsy')
#         Others= 'Others', _('Others')
        
#     class TissueBiopsy(models.TextChoices):
#         Needle_Biopsy = 'Needle Biopsy', 'Needle Biopsy'
#         Diagnostic_Radiology= 'Diagnostic_Radiology', 'Diagnostic Radiology'
#         Interventional_Radiology= 'Interventional_Radiology','Interventional Radiology'
#         Both_Diagnostic_and_Interventional_Radiology= 'Both_Diagnostic_and_Interventional_Radiology', 'Both Diagnostic and Interventional Radiology'
#         needle = 'needle', 'Needle biopsy'
#         cone = 'cone', 'Cone biopsy'
#         ct_guided = 'ct_guided', 'CT-guided biopsy'
#         ultrasound_guided = 'ultrasound_guided', 'Ultrasound-guided biopsy'
#         bone = 'bone', 'Bone biopsy'
#         bone_marrow = 'bone_marrow', 'Bone marrow biopsy'
#         liver = 'liver', 'Liver biopsy'
#         kidney = 'kidney', 'Kidney biopsy'
#         aspiration = 'aspiration', 'Aspiration biopsy'
#         prostate = 'prostate', 'Prostate biopsy'
#         skin = 'skin', 'Skin biopsy'
#         surgical = 'surgical', 'Surgical biopsy'
#         others = 'others', 'Others'
#     class SpecimenType(models.TextChoices):
#         Normal_tissue = 'Normal tissue', _('Normal tissue')
#         Cancer_tissue= 'Cancer tissue', _('Cancer tissue')
#         Diseased_tissue = 'Diseased tissue', _('Diseased tissue')
#         Others= 'Others', _('Others') 
#     class TumourType(models.TextChoices):
#         Others= 'Others', _('Others')
#         Benign = 'Benign', _('Benign')
#         Premalignant= 'Premalignant', _('Premalignant')
#         Malignant = 'Malignant', _('Malignant')
#         Metastatic= 'Metastatic', _('Metastatic')
            
#     class HistologicalType(models.TextChoices):
#         YES = 'yes', _('Yes')
#         NO = 'no', _('No')
#     class Gender(models.TextChoices):
#         YES = 'yes', _('Yes')
#         NO = 'no', _('No')
        
#     sample_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
#     user=models.ForeignKey(User, on_delete=PROTECT,default="") #will probably be Profile here(in the RLR website)
#     study=models.ForeignKey(Study, on_delete=models.PROTECT) #many to one relationship with the MetaTrait
#     #organism=models.CharField(max_length=200) #datalistcharfield, basically allows you to use <datalist> in this input field
#     tax_id = models.CharField(max_length=100)
#     category=models.CharField(max_length=30, choices=Category.choices)
#     method_used_for_sample_collection=models.CharField(max_length=30, choices=MethodUsed.choices)
#     type_of_tissue_biopsy=models.CharField(max_length=100, choices=TissueBiopsy.choices)
#     original_case_id=models.CharField(max_length=200, blank=True,default="")
#     #topographic_site=models.CharField(max_length=200, blank=True,default="")
#     specimen_type=models.CharField(max_length=30, choices=SpecimenType.choices)
#     specimen_source_organ=models.CharField(max_length=30, choices=HistologicalType.choices,blank=True)
#     specimen_source_tissue=models.CharField(max_length=30, choices=HistologicalType.choices,blank=True)
#     specimen_source_cell=models.CharField(max_length=30, choices=HistologicalType.choices,blank=True)
#     tumour_origin_site=models.CharField(max_length=200, blank=True)
#     tumour_type=models.CharField(max_length=30, choices=TumourType.choices,blank=True)
#     tumour_histological_type=models.CharField(max_length=30, choices=HistologicalType.choices,blank=True)
    
#     tumour_segment_acceptable=models.CharField(max_length=2000, blank=True)
#     tumour_percent_tumour_nuclei=models.CharField(max_length=2000, blank=True)
#     tumour_percent_total_cellularity=models.CharField(max_length=1500,blank=True)
#     tumour_percent_necrosis=models.CharField(max_length=50, blank=True)
   
#     tumour_progression=models.CharField(max_length=50,blank=False, default="")
#     tumour_recurrence=models.CharField(max_length=1500,blank=False,default="")
#     gender=models.CharField(max_length=50,choices=Gender.choices)
#     age_at_diagnosis=models.DateField()
#     #ethnicity=models.CharField(max_length=50,blank=False, default="")
#     #race=models.CharField(max_length=1500,blank=False,null=False)
    
    
#     class Meta:
#         ordering=['-created'] #to change the order in which the study objects appear in the dropdown 
    
#     def __str__(self):
#         return str(self.sample_id)

#     #get a desc from the model instance
#     #get_desc is being used in the admin to see the study characteristics
#     def get_desc(self):
#         return f'{self.user.profile.organization.name}'
    
#     def clean(self):
#         super().clean()
#        # self._validate_study_dates() #basically calling the validate functions in the clean method will ensure
#        # self._validate_temp() #that they are run before the save() method
#        # self._validate_light()
#        # self._validate_humidity()    
       
# #end Single Entry Submission   
# #-------------------------------------------    
# class samples_master(TimeStampedModel):
   
#     sample_id=models.CharField(max_length=100,unique=True, blank=True) #will also contain a callable function that will be used to autogenerate this id (use JS)
#     user=models.ForeignKey(User, on_delete=PROTECT,default="") #will probably be Profile here(in the RLR website)
#     study=models.ForeignKey(Study, on_delete=models.PROTECT) #many to one relationship with the MetaTrait
    
    
  
#     class Meta:
#         ordering=['-created'] #to change the order in which the study objects appear in the dropdown 
    
#     def __str__(self):
#         return str(self.sample_id)

#     #get a desc from the model instance
#     #get_desc is being used in the admin to see the study characteristics
#     def get_desc(self):
#         return f'{self.user.profile.organization.name}'
    
#     def clean(self):
#         super().clean()
        

class Experiment(TimeStampedModel):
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
class Slide(TimeStampedModel):
    class TNMStage(models.TextChoices):
        #None = 'None', _('None')
        none = 'none', 'None'
        stage_0 = 'stage_0', 'Stage 0'
        stage_i = 'stage_i', 'Stage I'
        stage_ii = 'stage_ii', 'Stage II'
        stage_iii = 'stage_iii', 'Stage III'
        stage_iv = 'stage_iv', 'Stage IV'
        unknown = 'unknown', 'Unknown'
        others = 'others', 'Others'
        
    class tumourStage(models.TextChoices):
        #None = 'None', _('None')
        Institute = 'Institute', _('Institute')
        Localized= 'Localized', _('Localized')
        Regional= 'Regional', _('Regional')
        Distant= 'Distant', _('Distant')
        Unknown= 'Unknown', _('Unknown')
        
    class FixativeUsed(models.TextChoices):
        Formalin = 'Formalin', _('Formalin')
        Bouin_Solution = 'Bouin solution', _('Bouin solution')
        B5 = 'B5', _('B5')
        Glutaraldehyde = 'Glutaraldehyde', _('Glutaraldehyde')
        Others= 'Others', _('Others')
       
        
    class StainingType(models.TextChoices):
        Hematoxylin = 'Hematoxylin', _('Hematoxylin')
        Eosin = 'Eosin', _('Eosin')
        Others= 'Others', _('Others')
        
    experiment=models.ForeignKey(Experiment, on_delete=PROTECT,null=True, blank=True)
    slide_id=models.CharField(max_length=2000, blank=True,default="")
    tnm_stage=models.CharField(max_length=30, choices=TNMStage.choices)
    staging_code=models.CharField(max_length=2000, blank=True,default="")
    tumour_stage=models.CharField(max_length=100, choices=tumourStage.choices)
    fixative_used=models.CharField(max_length=100, choices=FixativeUsed.choices)
    image_magnification=models.CharField(max_length=200, blank=True,default="")
    images_resolution=models.CharField(max_length=200, blank=True,default="")
    staining_type=models.CharField(max_length=30, choices=StainingType.choices)
    images_annotations=models.CharField(max_length=200, blank=True,default="")
    camera_pixel=models.CharField(max_length=200, blank=True,default="")
    effective_pixel=models.CharField(max_length=200, blank=True,default="")
    numerical_aperture=models.CharField(max_length=200, blank=True,default="")
    #acquired_image=models.CharField(max_length=200, blank=True,default="")
    #treatment_developmental_stage=models.ForeignKey(GrowthStage, on_delete=PROTECT, help_text="Example:fruit development stage", blank=True,default="")

    # def clean(self):
    #     #validates the form, if there is a treatment type of biotic/abiotic some of the fields need to be filled, otherwise they can remain empty
    #     super().clean()
    #     if ((self.first_name=="") or (self.treatment_developmental_stage is None
    #     ) or (self.treatment_value=="")) and (self.treatment_type!="none"):
    #         raise ValidationError(_('Treatment name, value and developmental stage needs to be filled in there is a biotic or an abiotic treatment'))

    
    def __str__(self):
        return str(self.slide_id)    
          
class Observation(TimeStampedModel):
    experiment=models.ForeignKey(Experiment, on_delete=PROTECT)
    image_name=models.CharField(max_length=50)
    web_document=models.FileField(upload_to='documents/',null=True,blank=True) #is uploaded to media_root/documents | this will be processed and saved in the observation table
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

class imaging_sub_types(models.Model):
    Imaging_Sub_Type_ID = models.AutoField(primary_key=True)
    Imaging_Sub_Type = models.CharField(max_length=1500)
    Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE)

class samples_common_fields(models.Model):
    Project_ID = models.CharField(max_length=50)
    Study_ID = models.CharField(max_length=50)
    Sample_ID = models.BigAutoField(primary_key=True)
    Sample_ID_Display = models.CharField(max_length=50, null=True)
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 
    Sample_Identifier = models.CharField(max_length=250)
    Taxon_ID = models.IntegerField()
    Organism_Name = models.CharField(max_length=250)
    Source_Organ = models.CharField(max_length=250)
    Laterality = models.CharField(max_length=50)
    Source_Tissue = models.CharField(max_length=250)
    Source_Cell = models.CharField(max_length=250)
    Number_of_Images = models.IntegerField()
    Field_ids_list = models.TextField(max_length=3500, null=True)
    Field_values_list = models.TextField(max_length=50000, null=True)
    Field_info_level = models.TextField(max_length=3500, null=True)
    Field_mandat_status = models.TextField(max_length=3500, null=True)

    class Meta:  
        db_table = "samples_common_fields"

class samples_master(models.Model):
      Field_ID = models.AutoField(primary_key=True)
      Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE)
      Form_Element_ID = models.ForeignKey(ibia_form_element_types, null=True, on_delete=models.CASCADE)
      Field_Name = models.CharField(max_length=3500, null=True)
      Information_Level = models.IntegerField()
      Mandatory_Status = models.IntegerField()

class project_info(models.Model):
    Project_ID = models.BigAutoField(primary_key=True)
    Project_Title = models.CharField(max_length=2500)

    class Meta:  
        db_table = "project_info"

class study_info(models.Model):
    Project_ID = models.ForeignKey(project_info, null=True, on_delete=models.CASCADE)
    Study_ID = models.BigAutoField(primary_key=True)
    Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE, db_column='Imaging_Type')
    Study_Title = models.CharField(max_length=2500)

class sample_info(models.Model):
    Project_ID = models.ForeignKey(project_info, null=True, on_delete=models.CASCADE)
    Study_ID = models.ForeignKey(study_info, null=True, on_delete=models.CASCADE)
    Sample_ID = models.BigAutoField(primary_key=True)

class sample_excel_file_upload_download(models.Model):
   study_id = models.CharField(max_length=250, null=True)
   sample_excel_file_nm = models.CharField(max_length=12500, null=True)
   file_status = models.CharField(max_length=250, null=True)
   user = models.ForeignKey(User, on_delete=PROTECT, null=True) 

   class Meta:
      db_table = "sample_exp_excel_template_file_upload_download"

class experiments_master(models.Model):
      Field_ID = models.AutoField(primary_key=True)      
      Field_Name = models.CharField(max_length=3500, null=True)
      Information_Level = models.IntegerField()
      Mandatory_Status = models.IntegerField()
      Form_Element_ID = models.ForeignKey(ibia_form_element_types, null=True, on_delete=models.CASCADE)
      Imaging_Type_ID = models.ForeignKey(imaging_types, null=True, on_delete=models.CASCADE)
      
class experiments_common_fields(models.Model):
    Project_ID = models.CharField(max_length=50)
    Study_ID = models.CharField(max_length=50)
    Sample_ID = models.CharField(max_length=50)
    Experiment_ID = models.BigAutoField(primary_key=True)
    Experiment_ID_Display = models.CharField(max_length=50, null=True)    
    Sample_Identifier = models.CharField(max_length=250, null=True)
    images_fnm_path = models.TextField(max_length=1500, null=True)
    images_md_checksum = models.TextField(max_length=1500, null=True) 
    experimental_design = models.TextField(max_length=1500, null=True)
    images_annotations_desc = models.TextField(max_length=1500, null=True) 
    instrument_name = models.CharField(max_length=250)
    instrument_manufacturer = models.CharField(max_length=250)
    instrument_model = models.CharField(max_length=250)             
    Field_ids_list = models.TextField(max_length=3500, null=True)
    Field_values_list = models.TextField(max_length=50000, null=True)
    Field_info_level = models.TextField(max_length=3500, null=True)
    Field_mandat_status = models.TextField(max_length=3500, null=True)
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 

    class Meta:  
        db_table = "experiments_common_fields"

class exp_excel_file_upload(models.Model):
   Study_ID = models.ForeignKey(study_info, null=True, on_delete=models.CASCADE)
   exp_excel_file = models.FileField(upload_to = 'upload_exp_excel_files')
   Study_Reference_ID = models.CharField(max_length=250, null=True)
   user = models.ForeignKey(User, on_delete=PROTECT, null=True) 

   class Meta:
      db_table = "exp_excel_template_file_upload"

class users_ftp_acc_info(models.Model):
    sr_no = models.AutoField(primary_key=True)
    host_name = models.CharField(max_length=250, null=True)
    username = models.CharField(max_length=250, null=True)
    password = models.CharField(max_length=250, null=True)
    upload_location = models.CharField(max_length=250, null=True)
    user = models.ForeignKey(User, on_delete=PROTECT, null=True) 

