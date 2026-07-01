from django.contrib.auth.models import Group, User
from .models import Organization,Country
from .models import Profile

#essentially checks if there is an 'Org admin' and sends him/them the approval mail or it sends it to the site admin
def getApprovalAuthority(org):
    grp = Group.objects.filter(name='Organization Admin').get()
    org_admin = Profile.objects.filter(organization=org).filter(group=grp)
    if org_admin.count() > 0:
        return org_admin
    else:
        grp = Group.objects.filter(name='Site Admin').get()
        site_admin = Profile.objects.filter(group=grp)
        return site_admin

def getApprovalAuthority(coun):
    grpcoun = Group.objects.filter(name='Country Admin').get()
    coun_admin = Profile.objects.filter(country=coun).filter(group=grpcoun)
    if coun_admin.count() > 0:
        return coun_admin
    else:
        grpcoun = Group.objects.filter(name='Site Admin').get()
        site_admin = Profile.objects.filter(group=grpcoun)
        return site_admin
