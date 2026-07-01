import csv
import os
from file_upload1.models import samples_distinct_fields, experiments_distinct_fields

def run():
    #file = open('corrections/aiims_fnm_correction_final.csv')
    #file = open('corrections/epsita_medhi_PSFD_dataset/corrected_exp_id_md5sum_119.csv')
    #file = open('corrections/IBIA_fnm_md5sum_final.csv')
    #file = open('corrections/AIIMS_HNC_zip_files_size.csv')
    file = open('corrections/IPD_brain_all_files_size_info.csv')
    #file = open('')
    read_file=csv.reader(file)

    #imaging_techniques_final.objects.all().delete()
    #imaging_types.objects.all().delete()
    #samples_master.objects.all().delete()

    for record in read_file:
        print(record)

        #imaging_techniques_final.objects.create(TechniqueName=record[0],DomainID=record[1])

        #samples_distinct_field = samples_distinct_fields.objects.get(Sample_ID=record[1])
        #samples_distinct_field.Sample_Identifier = record[0]
        #samples_distinct_field.save()

        #experiments_distinct_field = experiments_distinct_fields.objects.get(Experiment_ID=record[0])
        #experiments_distinct_field.images_md_checksum = record[1]
        #experiments_distinct_field.save()

        # AIIMS HNC data batch update (22-12-2025)
        #experiments_distinct_fields.objects.filter(images_fnm_path=record[0], Study_ID='CTS_1000000034').update(images_md_checksum_cal=record[1])
        #experiments_distinct_fields.objects.filter(images_fnm_path=record[1], Study_ID='CTS_1000000034').update(image_file_size=record[0])

        # IPD-Brain data batch update (27-01-2026)
        #experiments_distinct_fields.objects.filter(images_fnm_path=record[1], Study_ID='HISTOS_1000000035').update(image_file_size=record[0])
