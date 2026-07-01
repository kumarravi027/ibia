from typing import Counter
from django.contrib.auth.models import Group
from .apps import AppConfig
from .models import Country, Organization
from django.contrib.contenttypes.models import ContentType 

"""
The groups was initially used for permission/authorization. Currently not being used
This code is basically run each time migrate is done
"""
def populate_models(sender, **kwargs):
    group_list = [
        "Organization User",
        "Organization Admin",
        "Country Admin",
        "Site Admin"
    ]
    org_list = [
        "University of Delhi South Campus",
        "ICAR-Indian Agricultural Research Institute",
        "ICAR-National Bureau of Plant Genetic Resources",
        "ICAR-National Rice Research Institute",
        "ICAR-Indian Institute of Rice Research",
        "ICAR-Indian Agricultural Statistics Research Institute",
        "National Institute of Plant Genome Research",
        "Punjab Agriculture University",
        "Sher-e-Kashmir University of Agricultural Sciences and Technology",
        "Indira Gandhi Krishi Vishwavidyalaya",
        "Assam Agricultural University",
        "University of Agricultural Sciences (Bengaluru), ZARS",
        "Tamil Nadu Agriculture University",
        "Acharya N. G. Ranga Agricultural University, RARS"
    ]
    coun_list = [
        "INDIA",
        "USA"
    ]

    for group_name in group_list:
        group, created = Group.objects.get_or_create(name=group_name)
    # for org_name in org_list:
    #     org, created = Organization.objects.get_or_create(name=org_name)
    # for coun_name in coun_list:
    #     coun, created = Country.objects.get_or_create(name=coun_name)