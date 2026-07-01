import csv
import os
from django.db import connections
#from sample2.models import imaging_types, samples_master
#from sample2.models import samples_master, imaging_types, ibia_form_element_types
from file_upload1.models import samples_master, imaging_types, ibia_form_element_types, experiments_master, experiments_common_fields, InstrumentType, samples_distinct_fields

def run():
    #file = open('animal_sciences_imaging_techniques.csv')
    #file = open('plant_sciences_imaging_technologies.csv')
    #file = open('sample_master_histopathology_without_headers.csv')
    #file = open('sample_master_common_fields_without_headers.csv')
    #file = open('bulk_uploads/experiments_masters_Oct_06_2023_without_headers.csv')
    #file = open('bulk_uploads/instruments_type_histo.csv')
    #file = open('bulk_uploads/plant_photography.csv')
    #file = open('bulk_uploads/instruments_type_CT.csv')
    #file = open('bulk_uploads/instruments_type_X_Ray.csv')
    #file = open('bulk_uploads/instruments_type_MRI.csv')
    #file = open('bulk_uploads/instruments_type_Ultrasound.csv')
    #file = open('bulk_uploads/samples_master_plant_photography_metadata_April_4_2024.csv')
    #file = open('bulk_uploads/instruments_type_Plant_Photography.csv')
    #file = open('bulk_uploads/samples_master_CT_May_10_2024.csv')
    #file = open('bulk_uploads/samples_master_X_Ray_May_10_2024.csv')
    #file = open('bulk_uploads/samples_master_MRI_May_10_2024.csv')
    #file = open('bulk_uploads/samples_master_Histo_May_10_2024.csv')
    #file = open('corrections/aiims_fnm_correction_final.csv')
    #file = open('corrections/data.csv')
    file = open('corrections/cat_order.csv')
    #file = open('')
    read_file=csv.reader(file)

    #imaging_techniques_final.objects.all().delete()
    #imaging_types.objects.all().delete()
    #samples_master.objects.all().delete()

    for record in read_file:
        print(record)
        #print('1')
        #print(record[0],record[1],record[2])
        var_gp = record[0]
        cat_odr = record[1]        
        with connections['second_db'].cursor() as cursor:
                cursor.execute("""
                    UPDATE patient_info
                    SET category_order = %s
                    WHERE variable_group = %s
                """, [cat_odr, var_gp])
                print(f"Updated {var_gp}")

        #imaging_techniques_final.objects.create(TechniqueName=record[0],DomainID=record[1])
        #samples_distinct_field = samples_distinct_fields.objects.get(Sample_ID=record[1])
        #samples_distinct_field.Sample_Identifier = record[0]
        #samples_distinct_field.save()

        #imaging_types.objects.create(Imaging_Type=record[0],Domain_ID=record[1])

        #experiments_master.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=record[4]),Field_Name=record[0],Mandatory_Status=record[2],Information_Level=record[1],Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=record[3]))## For Specific Imaging Type Update

        ##samples_master.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=record[0]),Field_Name=record[1],Mandatory_Status=record[2],Information_Level=record[3],Form_Element_ID=ibia_form_element_types.objects.get(Form_Element_ID=record[4]))## For Specific Imaging Type Update
        #InstrumentType.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=record[0]),Equipment_Name=record[1],Equipment_Type=record[2],Manufacturer=record[3],Model=record[4],status="Approved",user_id=1)## For instruments list update
