from django import forms
from django.forms import ModelChoiceField
from django.forms import ModelForm, Textarea
from django.forms import inlineformset_factory



from file_upload1.models import Project,Collaborators,Publication,Link,Study,Experiment,Observation,imaging_types,samples_master,research_domain,samples_common_fields,excel_file_upload_download,experiments_common_fields,AdminMasterTable,experiments_master,InstrumentType,data_access_request
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Div, Row, Fieldset, ButtonHolder,HTML, Button, Submit, Column
from crispy_forms.bootstrap import InlineField, AppendedText
from ajax_select.fields import AutoCompleteSelectField, AutoCompleteField
from django.utils.safestring import mark_safe
from django.forms.widgets import CheckboxInput
from django.utils.html import format_html

from filtered_form.forms import FilteringForm

class PublicationForm(forms.ModelForm):
    class Meta:
        model = Publication
        fields = [
            'title',
            'authors',
            'doi',
            'year',
            'pubmed_id',
            'citations',
        ]
PublicationFormSet = inlineformset_factory(
    Project,
    Publication,
    form=PublicationForm,
    extra=1,
    can_delete=True
)
class LinkForm(forms.ModelForm):
    class Meta:
        model = Link
        fields = [
            'link_url',
            'link_type',
            'link_description',
        ]
LinkFormSet = inlineformset_factory(
    Project,
    Link,
    form=LinkForm,
    extra=1,
    can_delete=True
)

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

class CollaboratorsForms(forms.ModelForm):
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
        exclude=('project_id','db_status')
        model=Collaborators
        
CollaboratorsFormSet = inlineformset_factory(
    Project,
    Collaborators,
    form=CollaboratorsForms,
    extra=1,
    can_delete=True
)

class ObservationForm(forms.ModelForm):
    class Meta:
        model=Observation
        fields=['experiment','image_name','web_document']
    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, user,*args, **kwargs):
        super(ObservationForm,self).__init__(*args, **kwargs)
        self.fields['experiment'].queryset=Experiment.objects.filter(user=user)

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        exclude = ['project_id', 'user','db_status']
        widgets = {
            'Description': Textarea(attrs={'cols': 40, 'rows': 3}),            
            'any_other_information': Textarea(attrs={'cols': 20, 'rows': 3}),            
            'acknowledgments': Textarea(attrs={'cols': 20, 'rows': 3}),            
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Print the value of required for the db_status field
        # self.initial['db_status'] = 'D'
        
        # Your existing __init__ code
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.attrs['autocomplete'] = 'off'
        self.fields['Thumnail_Image'].help_text = "(A representative image to depict the types of images to be submitted in the Project/Study)"
        # self.fields['publication'].help_text = "(Preferably, PubMed ID/PubMed Central ID/URL)"
        self.fields['funder'].help_text = "(Name of the Funding Agency with address)"
        self.fields['ethics_statement'].help_text = "(Ethical Clearance Certificate (a scanned copy, preferably in pdf format), if applicable)"
        self.fields['associated_codes_repo'].help_text = "(URL of the repository having AI/ML codes, e.g., GitHub, Hugging Face, Zenodo, etc.)"
        
        self.helper.layout = Layout(
            Fieldset(" ",'Project_Title',
                     'Thumnail_Image',
                     Row(
                         Field('Description', wrapper_class="col-lg-12"),
                     ),
                     Row(
                        
                         Field('associated_codes_repo'),
                     ),
                     Row(
                         Field('funder', wrapper_class="col-lg-6"),
                         Field('grant_identifier', wrapper_class="col-lg-6"),
                     ),
                     Row(
                         Field('ethics_statement', wrapper_class="col-lg-6"),
                         Field('project_additional_files', wrapper_class="col-lg-6"),
                     ),
                     Row(
                         Field('any_other_information', wrapper_class="col-lg-6"),
                         Field('acknowledgments', wrapper_class="col-lg-6"),
                     ),
                     css_class="col-lg-10"
            )
        )

    def clean_Thumnail_Image(self):
        image = self.cleaned_data.get('Thumnail_Image', None)
        if image and not image == "N/A":  # Only validate if an image is uploaded
            extension = image.name.split('.')[-1].lower()
            if extension not in ['jpg', 'png', 'jpeg', 'png']:
                raise forms.ValidationError("Invalid file format. Only .jpg, .png, and .jpeg files are supported.")
        return image

    def clean_Description(self):
        description = self.cleaned_data.get('Description', '')
        word_count = len(description.split())

        if word_count > 300:
            raise forms.ValidationError("Description should not exceed 300 words. Currently, it has {} words.".format(word_count))

        return description

    
class UserProjectEdit(forms.ModelForm):
    class Meta:
        model = Project
        exclude=['project_id','user','db_status','project_additional_files','Thumnail_Image','ethics_statement'] #excluding the following fields from the form
        widgets = {
            'Description': Textarea(attrs={'cols': 40, 'rows': 3}),            
            'any_other_information': Textarea(attrs={'cols': 20, 'rows': 3}),            
            'acknowledgments': Textarea(attrs={'cols': 20, 'rows': 3}),          
            
        }
    def __init__(self, *args, **kwargs):
        super(UserProjectEdit,self).__init__(*args, **kwargs)     
        self.helper = FormHelper()
        self.helper.form_tag=False
        self.helper.attrs['autocomplete'] = 'off'
    #     #defining a custom layout for the Crispy form below
        self.helper.layout = Layout(
            Fieldset("",
                Div(
                    Div('Project_Title', css_class='col-lg-12'),                   
                    css_class='row'
                ),
                Div(
                    
                    Div('Description', css_class='col-lg-12 my-textarea-class', rows=4),
                    css_class='row'
                ),
                Div(
                    # Div('publication', css_class='col-lg-6'),    
                    Div('associated_codes_repo', css_class='col-lg-6'),
                    css_class='row'
                ),               
                Div(
                    Div('funder', css_class='col-lg-6'),                      
                     Div('grant_identifier', css_class='col-lg-6'),
                   
                    css_class='row'
                ),
                Div(
                     Div('acknowledgments', css_class='col-lg-6 my-textarea-class', rows=4),
                    Div('any_other_information', css_class='col-lg-6 my-textarea-class', rows=4),
                    css_class='row'
                ),
                          
                css_class="col-lg-12 p-0"
            )
        )
class PublicationFormSetHelper(FormHelper):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.form_tag = False

        self.layout = Layout(
             Fieldset("",
            Row(
                Field('title', wrapper_class="col-lg-6"),
                Field('authors', wrapper_class="col-lg-6",rows="1",style="height:38px;"),
                
               ),
            
            Row(
                Field('doi', wrapper_class="col-lg-6"),
                Field('year', wrapper_class="col-lg-6"),
               ),
            
            Row(
                Field('pubmed_id', wrapper_class="col-lg-6"),
                Field('citations', wrapper_class="col-lg-6"),
               ),
            css_class="col-lg-10"),
        )
        
class LinkFormSetHelper(FormHelper):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.form_tag = False

        self.layout = Layout(
            Fieldset(
                "",
                Row(
                    Field('link_url', wrapper_class="col-lg-6"),
                    Field('link_type', wrapper_class="col-lg-6"),
                ),
                Row(
                    Field(
                        'link_description',
                        wrapper_class="col-lg-12", rows="1",style="height:38px;" 
                    ),
                ),
                css_class="col-lg-10"
            )
        )

class ImgTypeModelChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return "%s" % (obj.Imaging_Type)
    
class StudyForm(forms.ModelForm):
    #Imaging_Type_ID = ImgTypeModelChoiceField(queryset=imaging_types.objects.all(), label='Imaging Type')
   
    class Meta:
        model = Study
        exclude=['study_id', 'user', 'project', 'Imaging_Type_ID'] #excluding the following fields from the form
        fields = ["title", "summary", "keywords", "study_additional_files", "modality_subtype","participant","release_date","rembi_version"]
        widgets = {
            'release_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),            
            
        }

class UserStudyEdit(forms.ModelForm):
    licence_type = forms.ChoiceField(choices=[('OA', 'Open Access'), ('MA', 'Managed Access')],
                 widget=forms.Select(attrs={'class': 'select custom-select', 'required': True}),
                label=format_html('Access Licence Type <i class="bi bi-info-circle-fill" data-toggle="tooltip"'
                'data-placement="top" title="Open Access study will be publicly available after Release Date, however, the Managed Access will be available upon reasonable request and approval from the IBIA review committee."></i>'))
    participant = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type': 'number'}),
        label=format_html('Participant <i class="bi bi-info-circle-fill" data-toggle="tooltip" data-placement="top" '
                          'title="Number of Study Participants/Specimens, e.g., Patients, Plants, Slides, etc."></i>')
    )
    keywords = forms.CharField(
        label=format_html('Keywords <i class="bi bi-info-circle-fill" data-toggle="tooltip" data-placement="top" '
                        ' title="Enter 2 to 5 Keywords, separated by semicolon only."></i>')
    )
    release_date = forms.DateField(
        label=format_html('Release Date  <i class="bi bi-info-circle-fill" data-toggle="tooltip" data-placement="top" '
        'title="The date on which your study will become publicly available. The embargo period can be upto one year from the date of study submission."></i>')
    )
    
    class Meta:
        model = Study
        exclude = ['study_id', 'user', 'project', 'study_additional_files', 'Imaging_Type_ID']
        fields = ["title", "summary", "keywords", "modality_subtype", "participant", "release_date", "licence_type"]
        widgets = {
            'release_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'summary': forms.Textarea(attrs={'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        super(UserStudyEdit, self).__init__(*args, **kwargs)
        self.fields['release_date'].help_text = "The release date of the data should not exceed more than 1 year."
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.attrs['autocomplete'] = 'off'
        self.helper.layout = Layout(
            Fieldset("",
                     Div(
                         Div('title', css_class='col-lg-4'),
                         Div('participant', css_class='col-lg-4' ),                         
                         Div('modality_subtype', css_class='col-lg-4'),
                         css_class='row'
                     ),
                     Div(
                         Div('summary', css_class='col-lg-12 my-textarea-class', rows=4),
                         css_class='row'
                     ),
                     Div(
                         Div('keywords', css_class='col-lg-4'),
                         Div('licence_type', css_class='col-lg-4'),
                         Div('release_date', css_class='col-lg-4'),
                         css_class='row'
                     ),
                     css_class="col-lg-12 p-0"
                     )
            ) 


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
        #exclude=['Study_ID', 'Sample_ID_Display', 'user', 'Project_ID', 'Sample_ID', 'Sample_Identifier', 'Taxon_ID', 'Organism_Name', 'Source_Organ', 'Laterality', 'Source_Tissue', 'Source_Cell', 'Cell_Organelle', 'Number_of_Images', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status'] #excluding the following fields from the form
        exclude=['Project_ID','Study_ID','Sample_Type_ID','Sample_Type_ID_Display','Organism_Name','Taxon_ID','Source_Organ','Laterality','Source_Tissue','Source_Cell','Cell_Organelle','Number_of_Images','db_status','user','created','modified','exp_update_status','exp_excel_id','sample_template_excel_id','sample_update_status']
        
        #model = excel_file_upload_download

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

class data_access_requestForm(forms.ModelForm):
    class Meta:
        model = data_access_request
        exclude = "__all__"

class samples_masterForm(forms.ModelForm):
    class Meta:
        model = samples_master
        exclude = "__all__"

class experiments_masterForm(forms.ModelForm):
    class Meta:
        model = experiments_master
        exclude = "__all__"

class SampleExcelUploadForm(forms.ModelForm):
    class Meta:
        model = excel_file_upload_download
        exclude = ['study_id', 'excel_file_nm', 'file_status','file_type','file_path', 'user', 'db_status','sample_type_id','created','modified']
        #exclude = "__all__"

class ExperimentFormFinal(forms.ModelForm):    
   
    class Meta:
        model = experiments_common_fields
        exclude=['Project_ID', 'Study_ID', 'Experiment_ID_Display', 'user', 'Sample_ID', 'Experiment_ID', 'experimental_design', 'images_annotations_desc', 'instrument_name', 'instrument_manufacturer', 'instrument_model', 'Field_ids_list', 'Field_values_list', 'Field_info_level', 'Field_mandat_status'] #excluding the following fields from the form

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
        exclude=['experiment_id','user','db_status'] #excluding the following fields from the form
            #fields = "__all__"
        widgets = {
               # 'start_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
            # # 'end_date':forms.DateInput(attrs={'class':'form-control', 'type':'date'}),
            }

class CollaboratorsFormSetHelper(FormHelper):
    
    def __init__(self, *args, **kwargs):
        super(CollaboratorsFormSetHelper, self).__init__(*args, **kwargs)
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
                
                    Field('email', wrapper_class="col-lg-3"),
                    Field('designation', wrapper_class="col-lg-3"),
                    Field('role', wrapper_class="col-lg-3"),
                    Field('orcid', wrapper_class="col-lg-3"),
            ),
                 Row(
                
                    
                    Field('organization_name', wrapper_class="col-lg-3"),
                    Field('url', wrapper_class="col-lg-3"),
                    Field('address',wrapper_class="col-lg-3",rows="1",style="height:38px;")
                ),
          
            css_class="col-lg-10"),
            )

class AdminMasterTableForm(forms.ModelForm):
    class Meta:
        model=AdminMasterTable
        exclude=('user','status','db_status','excel_file','excel_filename','Information_Level','Mandatory_Status','Form_Element_ID','remarks')
        
    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['Type'].help_text = "(Please select the category to which your metadata belongs.)"
        self.fields['Imaging_Type_ID'].help_text = "(Please select the Imaging Type to which your metadata belongs.)"
        self.fields['Name'].help_text = "(Please enter the name of the metadata field which needs to be included in the IBIA metadata field list. e.g., BMI, Hypertension, Diabetes, Smoking status, Plant growth phase, etc.)"
        self.fields['Imaging_Type_ID'].queryset = imaging_types.objects.all().order_by('Imaging_Type')
    
        self.helper = FormHelper()
        self.helper.form_tag = False
        #self.helper.attrs['autocomplete'] = 'off'
        self.helper.layout=Layout(
            Fieldset("",
            Row(
                Field('Type', wrapper_class="col-lg-3",placeholder="Select Type"),
            ),
            Row(
                Field('Imaging_Type_ID', wrapper_class="col-lg-3",placeholder="Enter Imaging Type"),
                Field('Name', wrapper_class="col-lg-3",placeholder="Enter Name"),
            ),
            HTML("<hr>"),
            css_class="col-lg-6 p-0"
            )
        )
       
        self.helper.help_text_inline=True
        self.helper.error_text_inline=False #to display form errors inline

class InstrumentTypeForm(forms.ModelForm):
    class Meta:
        model=InstrumentType
        exclude=('user','status','db_status','Instrument_file','Instrument_filename','remarks')
        
    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['Imaging_Type_ID'].help_text = "(Please select the Imaging Type for which you want to add instrument details.)"
        self.fields['Equipment_Name'].help_text = "(Please enter the Instrument Name which needs to be included in the IBIA Instruments list. e.g., MRI Machine, PET Machine, N/A, etc.)"
        self.fields['Equipment_Type'].help_text = "(Please enter the Instrument Type which needs to be included in the IBIA Instruments list. e.g., Open-Bore MRI Machine, Closed-Bore MRI Machine, N/A, etc.)"
        self.fields['Manufacturer'].help_text = "(Please enter the Instrument Manufacturer Name which needs to be included in the IBIA Instruments list. e.g., Lenovo, Hitachi Healthcare, Philips Healthcare, Leica, Zeiss, N/A, etc.)"
        self.fields['Model'].help_text = "(Please enter the Instrument Model Name which needs to be included in the IBIA Instruments list. e.g., Zeiss LSM 800, Olympus VS120, Nikon Ti2, Canon Aplio 500, N/A, etc.)"
        self.fields['Imaging_Type_ID'].queryset = imaging_types.objects.all().order_by('Imaging_Type')
    
        self.helper = FormHelper()
        self.helper.form_tag = False
        #self.helper.attrs['autocomplete'] = 'off'
        self.helper.layout=Layout(
            Fieldset("",
            Row(
                Field('Imaging_Type_ID', wrapper_class="col-lg-6",placeholder="Enter Imaging Type"),
            ),
            Row(
                Field('Equipment_Name', wrapper_class="col-lg-6",placeholder="Enter Equipment Name"),

                Field('Equipment_Type', wrapper_class="col-lg-6",placeholder="Enter Equipment Type"),
            ),
            Row(
                Field('Manufacturer', wrapper_class="col-lg-6",placeholder="Enter Manufacturer"),

                Field('Model', wrapper_class="col-lg-6",placeholder="Enter Model"),
            ),
            HTML("<hr>"),
            css_class="col-lg-12 p-0"
            )
        )
       
        self.helper.help_text_inline=True
        self.helper.error_text_inline=False #to display form errors inline

class AdminMasterTableBulkForm(forms.ModelForm):
    excel_file = forms.FileField(required=True, label="Upload Excel File")
    class Meta:
        model=AdminMasterTable
        exclude=('user','status','db_status','Type','Imaging_Type_ID','Name','excel_filename','Information_Level','Mandatory_Status','Form_Element_ID','remarks')

    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.helper = FormHelper()
        self.helper.form_tag = False
        #self.helper.attrs['autocomplete'] = 'off'
        self.helper.layout=Layout(
            Fieldset("",
             Row(
                    Field('excel_file', wrapper_class="col-lg-6", placeholder="Upload Excel File"),
                ),
            HTML("<hr>"),
            css_class="col-lg-12 p-0"
            )
        )

        self.helper.help_text_inline=True
        self.helper.error_text_inline=False #to display form errors inline

    def clean(self):
        cleaned_data = super().clean()
        excel_file = cleaned_data.get('excel_file')

        if not excel_file:
            self.add_error('excel_file', 'This field is required.')

        return cleaned_data
        
class InstrumentTypeBulkForm(forms.ModelForm):
    Instrument_file = forms.FileField(required=True, label="Upload Excel File")
    class Meta:
        model=InstrumentType
        exclude=('user','status','db_status','Imaging_Type_ID','Instrument_filename','Equipment_Name','Equipment_Type','Manufacturer','Model','remarks')

    #overwritng the form fields of FK to only display the studies i.e. uploaded by the user
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.helper = FormHelper()
        self.helper.form_tag = False
        #self.helper.attrs['autocomplete'] = 'off'sett
        self.helper.layout=Layout(
            Fieldset("",
             Row(
                    Field('Instrument_file', wrapper_class="col-lg-3", placeholder="Upload Excel File"),
                ),
            HTML("<hr>"),
            css_class="col-lg-2 p-0"
            )
        )

        self.helper.help_text_inline=True
        self.helper.error_text_inline=False #to display form errors inline

    def clean(self):
        cleaned_data = super().clean()
        excel_file = cleaned_data.get('Instrument_file')

        if not excel_file:
            self.add_error('Instrument_file', 'This field is required.')

        return cleaned_data
