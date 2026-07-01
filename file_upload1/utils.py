from django.contrib.admin.utils import flatten
import pandas as pd
import numpy as np
import regex as re

"""
Code to generate csv for Step 2 of Submit Data (used in 'observation_template_generate' view)
"""
def generate_csv(study_id,project,biological_replicates,technical_replicates,
                        trait_names,tissues,accessions, treatment_name, treatment_value):
        #for the length of the accession list
        accession_length=len(accessions)
        # print(trait_names,tissues, accessions)
        columns_req=['sr_no','study_id','project_name','treatment_agent','treatment_qualifier',
                    'trait_name','tissue','accession'] #names of the columns in the final dataframe
        #to generate the list of biological and technical replicates (b1_t1, b1_t2, ...)
        b=['b'+str(i) for i in range(1,biological_replicates+1)]
        t=['t'+str(i) for i in range(1,technical_replicates+1)]
        #print(b,t)
        final=flatten([[i+"_"+j for j in t] for i in b]) #joining the above 2 lists to form b1_t1,b1_t2,...,etc.
        columns_req.append(final)
        # print(columns_req)
        final_df=pd.DataFrame(columns=flatten(columns_req)) #creating an empty dataframe with all of the req cols, including the b1_t1,b1_t2,etc.
        trait_rows=[]
        tissue_rows=[]
        # print(accessions)
        # print(trait_names, tissues)

        for i,j in zip(trait_names,tissues):
            trait_rows.append([i]*accession_length) #creating lists of trait and tissue 
            tissue_rows.append([j]*accession_length) #here each trait and tissue is repeated for all accessions
        #eg - if there are 2 traits for 10 accessions then there will be 20 rows, 10 rows with 1st trait and 10 rows with the 2nd trait (same for tissue)

        trait_rows=flatten(trait_rows) 
        tissue_rows=flatten(tissue_rows)
        print(trait_rows)
        print(tissue_rows)
        trait_nos=len(set(trait_names)) #find the unique no. of traits, currently not being used

        #below, I am generating lists for all cols which have constant values
        #the logic used here is that the const value will be repeated by accession_length*trait_names
        #eg- for 10 accessions with 2 traits the study_id column will have 20 rows (same logic will be used for all other const values)
        study_id_rows=[study_id]*(accession_length)*len(trait_names)
        project_rows=[project]*(accession_length)*len(trait_names)
    
        accession_rows=accessions*len(trait_names) #the list of accessions will be repeated for each trait, 
        print(accession_rows)
        # print(meta_trait_rows)
        # print(len(study_id_rows), len(meta_trait_rows),
        #     len(trait_rows),len(tissue_rows))
        #filling the final_df
        """
        Once I have generated lists for each of the columns, I will populate the empty df with the above generated lists
        I have performed the generate_csv in such a way because using for loops to populate each value is computationally expensive
        Please use an alternative method for template generation if you come across a better solution
        """
        
        final_df['study_id']=study_id_rows
        final_df['project_name']=project_rows
        final_df['trait_name']=trait_rows
        final_df['tissue']=tissue_rows
        final_df['sr_no']=[i for i in range(1,(accession_length*len(trait_names))+1)]
        final_df['accession']=accession_rows
        final_df['treatment_agent']=treatment_name
        final_df['treatment_qualifier']=treatment_value
        return final_df