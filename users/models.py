from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

if settings.DATABASES.get('default').get('ENGINE').lower() == 'djongo':
    try:
        from djongo import models
    except ImportError:
        print("djongo not available to connect to mongo, exiting...")
        exit(1)
else:
    from django.db import models

from django.contrib.auth.models import User
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

class Organization(models.Model):
    name = models.CharField(unique=True, max_length=150)

    def __str__(self):
        return self.name

class Country(models.Model):
    countryname = models.CharField(blank=True, max_length=150)
    countrycode = models.CharField(max_length=10,blank=True)
    status = models.CharField(max_length=5,blank=True)

    def __str__(self):
        return self.countryname

class State(models.Model):
    statename = models.CharField(max_length=150 ,blank=True)
    statecode = models.CharField(max_length=10,blank=True)
    country = models.ForeignKey(Country, verbose_name="Select Country", on_delete=models.PROTECT)
    status = models.CharField(max_length=5 ,blank=True)
    color = models.CharField(max_length=7, blank=True, default='#FFFFFF')
    latitude = models.FloatField(null=True, blank=True)  # Add latitude field
    longitude = models.FloatField(null=True, blank=True)  # Add longitude field

    def __str__(self):
        return self.statename


class AdditionalRecipients(models.Model):
    name = models.CharField(max_length=300)
    email= models.EmailField(max_length=300, unique=True)
    designation=models.CharField(max_length=300)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
"""
The Profile model is a OneToOneField with the User model, this has been created in order to extend the fields of the 
django User model.
"""
class Profile(models.Model):

    class Designation(models.TextChoices):
        PI="Principal Investigator",_("Principal Investigator")
        CO_PI="Co-Principal Investigator",_("Co-Principal Investigator")
        SCI="Scientist",_("Scientist")
        POSTDOC = "Postdoctoral Researcher", _("Postdoctoral Researcher")
        RESEARCHER = "Research Scholar", _("Research Scholar")
        OTHERS = "Others", _("Others")  #value,label

        
    user = models.OneToOneField(User, on_delete=models.PROTECT)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(max_length=150, unique=True)
    organization = models.ForeignKey(Organization, default=1, on_delete=models.CASCADE)
    designation=models.CharField(max_length=30, choices=Designation.choices, default=Designation.PI)
    group = models.ForeignKey(Group, default=1 ,on_delete=models.PROTECT)
    email_confirmed = models.BooleanField(default=False)
    country_id = models.ForeignKey('Country', on_delete=models.PROTECT , null=True, blank=True, default=1)
    state = models.ForeignKey(State, on_delete=models.PROTECT, null=True, blank=True)
    orcid = models.CharField(max_length=100, blank=False, null=True)
    ftp_username=models.CharField(max_length=100, blank=True)
    ftp_password=models.CharField(max_length=100, blank=True)
    reason=models.CharField(max_length=1500, blank=True)
    #Project_summary=models.CharField(max_length=1500, blank=True)
    reviewer_status = models.CharField(max_length=250, default = "A")
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username

    

@receiver(post_save, sender=User) #creates a profile each time the User object gets saved.
def update_profile_signal(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    instance.profile.save()

