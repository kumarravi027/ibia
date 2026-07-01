from django import forms
from django.forms import ModelChoiceField
from django.forms import ModelForm, Textarea

from file_upload1.models import Project,Treatment,Study,Slide,Experiment,Observation,imaging_types,samples_master,study_info,research_domain,samples_common_fields,sample_excel_file_upload_download,experiments_common_fields,exp_excel_file_upload
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Div, Row, Fieldset, ButtonHolder,HTML, Button, Submit,Column
from crispy_forms.bootstrap import InlineField, AppendedText
from ajax_select.fields import AutoCompleteSelectField, AutoCompleteField
from django.utils.safestring import mark_safe
from django.forms.widgets import CheckboxInput

### To Display Study IDs List in Sample Form
class ProjectResDomChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return "%s" % (obj.Research_Domain_Name)
    
### To Display Fields List in Sample Form
class SampleFieldsModelChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return "%s %s" % (obj.Imaging_Type_ID, obj.Field_Name)

### To Display Study IDs List in Sample Form
class SampleModelChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return "%s %s" % (obj.Imaging_Type, obj.study_id)

### To Display Project IDs List in Study Form
class ProjectModelChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return "%s" % (obj.Project_ID)
        
class ListTextWidget(forms.TextInput):
    def __init__(self, data_list, name, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._name = name
        self._list = data_list
        self.attrs.update({'list':'list_%s' % self._name, 'autocomplete':'off'})

    def render(self, name, value, attrs=None):
        text_html = super().render(name, value, attrs=attrs)
        data_list = '<datalist id="list_%s">' % self._name
        for item in self._list:
            data_list += '<option value="%s">' % item
        data_list += '</datalist>'

        return (text_html + data_list)


class SlideForms(forms.ModelForm):
    #blank and null equals True does not work by itself, have to write req=False in the field part
    #treatment_developmental_stage=AutoCompleteSelectField('stage_tag',show_help_text=False,required=False) 
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Tooltip
        # self.fields['treatment_developmental_stage'].label = mark_safe("<span>Treatment developmental stage <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='The developmental stage at which treatment was given'></i></span>")
        # self.fields['first_name'].label=mark_safe("<span>Treatment Agent <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='Biotic:Pathogen Name, Abiotic:Environmental Condition'></i></span>")
        # self.fields['treatment_value'].label=mark_safe("<span>Treatment Qualifier <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='Biotic:Strain Name, Abiotic:Concentration of Agent'></i></span>")
        # self.fields['treatment_description'].label = mark_safe("<span>Treatment description <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='A short description of how the treatment was given'></i></span>")


        self.helper = FormHelper()
        self.helper.attrs['autocomplete']='off'
        self.helper.form_tag=False #this is used to specify that we do not need a <form> tag around the form fields
        self.helper.help_text_inline=True
        self.helper.error_text_inline=False #to display form errors inline


    class Meta:
        exclude=('experiment',)
        model=Slide
class TreatmentForms(forms.ModelForm):
    #blank and null equals True does not work by itself, have to write req=False in the field part
    #treatment_developmental_stage=AutoCompleteSelectField('stage_tag',show_help_text=False,required=False) 
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Tooltip
        # self.fields['treatment_developmental_stage'].label = mark_safe("<span>Treatment developmental stage <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='The developmental stage at which treatment was given'></i></span>")
        # self.fields['first_name'].label=mark_safe("<span>Treatment Agent <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='Biotic:Pathogen Name, Abiotic:Environmental Condition'></i></span>")
        # self.fields['treatment_value'].label=mark_safe("<span>Treatment Qualifier <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='Biotic:Strain Name, Abiotic:Concentration of Agent'></i></span>")
        # self.fields['treatment_description'].label = mark_safe("<span>Treatment description <i class='bi bi-info-circle-fill' data-toggle='tooltip' data-placement='top' title='A short description of how the treatment was given'></i></span>")


        self.helper = FormHelper()
        self.helper.attrs['autocomplete']='off'
        self.helper.form_tag=False #this is used to specify that we do not need a <form> tag around the form fields
        self.helper.help_text_inline=True
        self.helper.error_text_inline=False #to display form errors inline


    class Meta:
        exclude=('project_id',)
        model=Treatment

class ObservationForm(forms.ModelForm):
    class Meta:
        model=Observation
        fields=['experiment','image_name','web_document']
    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, user,*args, **kwargs):
        super(ObservationForm,self).__init__(*args, **kwargs)
        self.fields['experiment'].queryset=Experiment.objects.filter(user=user)

class ProjectForm(forms.ModelForm):
    #Research_Domain = ProjectResDomChoiceField(queryset=research_domain.objects.all(), label='Research Domain / Area')   
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag=False
        self.helper.attrs['autocomplete'] = 'off'
        #defining a custom layout for the Crispy form below
        self.helper.layout = Layout(
                    Fieldset(" ",'Project_Title',
                     'Thumnail_Image', # Aliased as 'Project Thumb'
                     
                     Row(
                     Field('Description', wrapper_class="col-lg-12"),                     
                    #Field('experimental_design', wrapper_class="col-lg-4"),
                    ),
                    Row(
                    #Field('keywords', wrapper_class="col-lg-4"),
                    #Field('Research_Domain', wrapper_class="col-lg-6"),                    
                    Field('publication', wrapper_class="col-lg-6"),
                    Field('funder', wrapper_class="col-lg-6"),
                    #Field('experimental_design', wrapper_class="col-lg-4"),
                    ),
                     Row(
                    #Field('start_date', wrapper_class="col-lg-4"),                    
                    Field('grant_identifier', wrapper_class="col-lg-6"),
                    Field('ethics_statement', wrapper_class="col-lg-6"),
                    ),
                      Row(
                    
                    Field('additional_information', wrapper_class="col-lg-6"),
                   
                    ),
                     
                    #HTML("<hr>"), 
                     css_class="col-lg-10"),
            )       
               

    class Meta:
        model = Project
        exclude=['project_id','user'] #excluding the following fields from the form
        widgets = {
            'start_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
            'Description': Textarea(attrs={'cols': 40, 'rows': 5}),            
        }
        
class ImgTypeModelChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return "%s" % (obj.Imaging_Type)
    
class StudyForm(forms.ModelForm):
    #Imaging_Type_ID = ImgTypeModelChoiceField(queryset=imaging_types.objects.all(), label='Imaging Type')
   
    class Meta:
        model = Study
        exclude=['study_id', 'user', 'project', 'Imaging_Type_ID'] #excluding the following fields from the form
        fields = ["title", "summary", "keywords","modality_subtype","participant","release_date"]
        widgets = {
            'release_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),            
            
        }
        # widgets = {
        #     'instrument_imaging_study':forms.CheckboxInput(attrs={'value': 'instrument imaging study'}),
        #     'instrument_manufacturer':forms.CheckboxInput(attrs={'value': 'instrument manufacturer'}),
        #     'instrument_model':forms.CheckboxInput(attrs={'value': 'instrument model'}),
        #     }
    # def clean_checkbox_field(self):
    #         value = self.cleaned_data['instrument_imaging_study']
    #         if value == 'instrument imaging study':
    #             return value
    #         else:
    #             return ''
    # def save(self, commit=True):
    #     instance = super().save(commit=False)
    #     checkbox_value = self.cleaned_data.get('instrument_imaging_study', None)
    #     instance.instrument_imaging_study = checkbox_value
    #     if commit:
    #         instance.save()
    #     return instance
    #def clean(self):
        #cleaned_data = super().clean()
        # value = cleaned_data.get('instrument_imaging_study')
        # if value == 'instrument imaging study':
        #     cleaned_data['instrument_imaging_study'] = 'instrument imaging study'
        # else:
        #     cleaned_data['instrument_imaging_study'] = 'instrument imaging study'
        # value = cleaned_data.get('instrument_manufacturer')
        # if value == 'instrument manufacturer':
        #     cleaned_data['instrument_manufacturer'] = 'instrument manufacturer'
        # else:
        #     cleaned_data['instrument_manufacturer'] = 'instrument manufacturer'
        # value = cleaned_data.get('instrument_model')
        # if value == 'instrument model':
        #     cleaned_data['instrument_model'] = 'instrument model'
        # else:
        #     cleaned_data['instrument_model'] = 'instrument model'
        #return cleaned_data
    
   
class SampleForm(forms.ModelForm):    
   
    class Meta:
        model = samples_common_fields
        exclude=['Study_ID', 'Sample_ID_Display', 'user', 'Project_ID', 'Sample_ID', 'Sample_Identifier', 'Taxon_ID', 'Organism_Name', 'Source_Organ', 'Laterality', 'Source_Tissue', 'Source_Cell', 'Number_of_Images', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status'] #excluding the following fields from the form
        #fields = ["title", "summary", "keywords","modality_subtype","participant","release_date"]
        # widgets = {
        #     'release_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
        #     }

# class SampleForm(forms.ModelForm):
#     study_id = SampleModelChoiceField(queryset=Study.objects.all(), label='Select Study ID')
#     Fields_List = SampleFieldsModelChoiceField(queryset=samples_master.objects.all(), label='Select from Imaging Technology-Specific Fields')    
#     project = ProjectModelChoiceField(queryset=Project.objects.all(), label='Select Project ID')   
  
              
#     class Meta:
#             model = Study
#             fields = "__all__"   

class SampleExcelUploadForm(forms.ModelForm):
    class Meta:
        model = sample_excel_file_upload_download
        exclude = ['Study_ID', 'sample_excel_file_nm', 'file_status', 'user']

class ExperimentFormFinal(forms.ModelForm):    
   
    class Meta:
        model = experiments_common_fields
        exclude=['Project_ID', 'Study_ID', 'Experiment_ID_Display', 'user', 'Sample_ID', 'Experiment_ID', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_manufacturer', 'instrument_model', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status'] #excluding the following fields from the form

class ExperimentExcelUploadForm(forms.ModelForm):
    class Meta:
        model = exp_excel_file_upload
        exclude = ['Study_ID', 'exp_excel_file', 'Study_Reference_ID', 'user']    

class ObservationForm(forms.ModelForm):
    class Meta:
        model=Observation
        fields=['experiment','image_name','web_document']
    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, user,*args, **kwargs):
        super(ObservationForm,self).__init__(*args, **kwargs)
        self.fields['experiment'].queryset=Experiment.objects.filter(user=user)
        
class ExperimentForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag=False
        self.helper.attrs['autocomplete'] = 'off'
        #defining a custom layout for the Crispy form below
        self.helper.layout = Layout(
                Fieldset(" ",
                Row(
                Field('sample', wrapper_class="col-lg-12"),
                #Field('file_format', wrapper_class="col-lg-6"),
                
                ),
                Row(
                
                Field('title', wrapper_class="col-lg-12"),
                
                ),
                css_class="col-lg-10"),
                )   
                #Env Conditions
                # Fieldset("",
                # HTML("<h2 class='form_title'>Growth & Environmental Conditions</h2>"),
                # Row(
                #     Field('temperature_ll', wrapper_class='col-lg-6'),
                #     Field('temperature_ul', wrapper_class='col-lg-6'),
                # ),
                # Row(
                #     Field('light_ll', wrapper_class='col-lg-5'),
                #     Field('light_ul', wrapper_class='col-lg-5'),
                #     Field('light_unit', wrapper_class='col-lg-2'),
                    
                # ),
                # Row(
                #     Field('humidity_ll', wrapper_class='col-lg-6'),
                #     Field('humidity_ul', wrapper_class='col-lg-6'),
                # ),
                # Field('other_conditions'), css_class='col-lg-10'
                # )
            

    class Meta:
        model = Experiment
        exclude=['experiment_id','user'] #excluding the following fields from the form
            #fields = "__all__"
        widgets = {
               # 'start_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
            # # 'end_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
            }
class SlideFormSetHelper(FormHelper):
    
    def __init__(self, *args, **kwargs):
        super(SlideFormSetHelper, self).__init__(*args, **kwargs)
        self.form_tag = False
        self.layout=Layout(
            Fieldset("",
            Row(
                Field('slide_id', wrapper_class="col-lg-4"),
                Field('tnm_stage', wrapper_class="col-lg-4"),
                Field('staging_code', wrapper_class="col-lg-4"),
            ),
            Row(
                
                Field('tumour_stage', wrapper_class="col-lg-4"),
                 Field( 'fixative_used', wrapper_class="col-lg-4"),
                Field('image_magnification', wrapper_class="col-lg-4"),
            ),
            Row(
               
                Field('images_resolution', wrapper_class="col-lg-4"),
                Field('staining_type', wrapper_class="col-lg-4"),
                Field('images_annotations', wrapper_class="col-lg-4"),
                
            ),
           
             Row(
                Field('camera_pixel', wrapper_class="col-lg-4"),
                Field('effective_pixel', wrapper_class="col-lg-4"),
                Field('numerical_aperture', wrapper_class="col-lg-4"),
            ),
              
            # 'treatment_duration',
            # 'treatment_description',
            HTML("<hr>"), 
            css_class="col-lg-10"),
            )
class TreatmentFormSetHelper(FormHelper):
    
    def __init__(self, *args, **kwargs):
        super(TreatmentFormSetHelper, self).__init__(*args, **kwargs)
        self.form_tag = False
        self.layout=Layout(
            Fieldset("",
             Row(
                Field('title', wrapper_class="col-lg-3"),
                Field('first_name', wrapper_class="col-lg-3"),
                Field('middle_name', wrapper_class="col-lg-3"),
                Field('last_name', wrapper_class="col-lg-3"),
                
            ),
            Row(
                
                Field( 'email', wrapper_class="col-lg-4"),
                Field('designation', wrapper_class="col-lg-4"),
                #Field('organization', wrapper_class="col-lg-4"),
            ),
          
            # Row(
            #     Field('first_name', wrapper_class="col-lg-6"),
            #     Field('middle_namel_stage', wrapper_class="col-lg-6",placeholder="Enter text to search"),
                
            # ),
            # Row(
            #     Field('treatment_name', wrapper_class="col-lg-6"),
            #     Field('treatment_value', wrapper_class="col-lg-6"),
            # ),
            # 'treatment_duration',
            # 'treatment_description',
            #HTML("<hr>"), 
            css_class="col-lg-10"),
            )
