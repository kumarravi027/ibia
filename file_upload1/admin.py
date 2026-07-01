from django.contrib import admin
from file_upload1.models import Project,Collaborators,Study,Experiment,Observation,ibia_form_element_types,research_domain,imaging_types,imaging_sub_types,samples_common_fields,samples_master
from django.contrib.auth.models import User

# Register your models here.
"""
Each ModelAdmin type class defined below is to specifically change the django admin page for each of those models.
Basically here I can show additional columns for the listviews of these models in django admin
"""
class ProjectAdmin(admin.ModelAdmin):
    list_display=('project_id','get_desc','created','display_username') #get_desc is a method inside the project model
    #list_filter=('meta_trait',)
    
    def display_username(self,obj):
        return f'{obj.user.username}'
    
    display_username.short_description = 'Uploaded By'

class StudyAdmin(admin.ModelAdmin):
    list_display=('study_id','get_desc','created','display_username') #get_desc is a method inside the Study model
    #list_filter=('meta_trait',)
    
    def display_username(self,obj):
        return f'{obj.user.username}'
    
    display_username.short_description = 'Uploaded By'
class SampleAdmin(admin.ModelAdmin):
    list_display=('sample_id','get_desc','created','display_username') #get_desc is a method inside the Study model
    #list_filter=('meta_trait',)
    
    def display_username(self,obj):
        return f'{obj.user.username}'
    
    display_username.short_description = 'Uploaded By'
class ExperimentAdmin(admin.ModelAdmin):
    list_display=('experiment_id','get_desc','created','display_username') #get_desc is a method inside the Study model
    #list_filter=('meta_trait',)
    
    def display_username(self,obj):
        return f'{obj.user.username}'
    
    display_username.short_description = 'Uploaded By'
# class MetaTraitAdmin(admin.ModelAdmin):
#     list_display=('meta_trait_id','name','created','display_username')

#     def display_username(self,obj):
#         return f'{obj.meta_trait_user}'
    
#     display_username.short_description = 'Created By'

class CollaboratorsAdmin(admin.ModelAdmin):
    list_display=('project','first_name','created','display_username')

    def display_username(self,obj):
        return f'{obj.project.user.username}'
    
    display_username.short_description = 'Created By'
    
class SlideAdmin(admin.ModelAdmin):
    list_display=('experiment','slide_id','created','display_username')

    def display_username(self,obj):
        return f'{obj.experiment.user.username}'
    
    display_username.short_description = 'Created By'

# class TraitAdmin(admin.ModelAdmin):
#     list_display=('project','display_trait_name','display_username')

#     def display_trait_name(self,obj):
#         return f'{obj.trait_id.variable_name}'

#     def display_username(self,obj):
#         return f'{obj.project.user.username}'
    
#     display_trait_name.short_description = 'Trait Name'
#     display_username.short_description = 'Created By'

class ObservationAdmin(admin.ModelAdmin):
    list_filter=('experiment',)


# class VariableAdmin(admin.ModelAdmin):
#     list_display=('variable_name','created','display_username')

#     def display_username(self,obj):
#         return f'{obj.variable_user}'
    
#     display_username.short_description = 'Created By'

# class TissueAdmin(admin.ModelAdmin):
#     list_display=('tissue_name','created','display_username')

#     def display_username(self,obj):
#         return f'{obj.tissue_user}'
    
#     display_username.short_description = 'Created By'

# class GrowthAStageAdmin(admin.ModelAdmin):
#     list_display=('growth_stage_name','created','display_username')

#     def display_username(self,obj):
#         return f'{obj.growth_stage_user}'
    
#     display_username.short_description = 'Created By'

# class MethodAdmin(admin.ModelAdmin):
#     list_display=('method_name','created','display_username')

#     def display_username(self,obj):
#         return f'{obj.method_user}'
    
#     display_username.short_description = 'Created By'

admin.site.register(Project,ProjectAdmin)
admin.site.register(Collaborators, CollaboratorsAdmin)
admin.site.register(Study,StudyAdmin)
#admin.site.register(Sample,SampleAdmin)
admin.site.register(Experiment,ExperimentAdmin)
admin.site.register(Observation,ObservationAdmin)
admin.site.register(ibia_form_element_types)
admin.site.register(research_domain)
admin.site.register(imaging_types)
admin.site.register(imaging_sub_types)
admin.site.register(samples_common_fields)
admin.site.register(samples_master)
