from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Organization, Profile,Country,State


class SignUpForm(UserCreationForm): # User Registration Form

    class Meta:
        model = User
        exclude = ['created','modified']
        fields = ('username', 'email', 'first_name', 'last_name', 'organization', 'designation', 'password1', 'password2', 'country','state', 'orcid')
       
    email = forms.EmailField(max_length=150)
    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    organization = forms.ModelChoiceField(queryset=Organization.objects.all().order_by('name'), empty_label="**Select Organization**")
    designation = forms.ChoiceField(choices=Profile.Designation.choices) #used choicefield instead of modelchoicefield
    country = forms.ModelChoiceField(
        queryset=Country.objects.all(),
        empty_label="Select Country",
        required=True
    )
    
    state = forms.ModelChoiceField(
        queryset=State.objects.all(),  # Initially empty
        required=False,
        empty_label="Select State"
    )
    orcid = forms.CharField(required=False,max_length=100)
    
    #Project_summary=forms.CharField(required=True, max_length=1500, widget=forms.Textarea(attrs={'rows': 4}))
   
    
    def clean(self):
        email=self.cleaned_data.get('email')
        username=self.cleaned_data.get('username')
        
        if User.objects.filter(email=email): #checks for a unique email
            raise ValidationError({'email':'User with this email already exists'})
        if User.objects.filter(username=username): #checks for a unique username
            raise ValidationError({'username':'User with this username already exists'})


# class ReasonForm(forms.Form):
#         reason = forms.CharField(required=True,max_length=1500)

class ResendActivationForm(forms.Form):
        registered_email = forms.EmailField(max_length=150)

class UserProfileEdit(UserCreationForm): # User Registration Form
    organization = forms.ModelChoiceField(queryset=Organization.objects.all(), empty_label="**Select Organization**")
    designation= forms.ChoiceField(choices=Profile.Designation.choices) #used choicefield instead of modelchoicefield
    
    class Meta:
        model = User
        fields = ('organization','designation')
    
