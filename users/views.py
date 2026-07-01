from django.http import request
from django.shortcuts import render, redirect, get_object_or_404, HttpResponseRedirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_str, force_bytes
from django.contrib.auth.forms import PasswordResetForm
from django.db.models.query_utils import Q
from django.db import IntegrityError
from django.template.loader import render_to_string
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.mail import send_mail
from .models import Profile , AdditionalRecipients,State,Country
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import UpdateView
from django.template.loader import render_to_string
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from .tokens import account_activation_token
from .forms import SignUpForm, ResendActivationForm, UserProfileEdit
from .authSupport import getApprovalAuthority
import smtplib
from django.core.mail import send_mail
from django import template
from email.mime.multipart import MIMEMultipart
from django.utils import timezone
from django.http import JsonResponse

timezone.activate('Asia/Kolkata')

email_from =  'IBDC Support <ibiasupport@ibdc.rcb.res.in>'


# email_default_admin = settings.EMAIL_DEFAULT_ADMIN
def password_reset_request(request):

	if request.method == "POST":
		password_reset_form = PasswordResetForm(request.POST)
		if password_reset_form.is_valid():
			data = password_reset_form.cleaned_data['email']
			associated_users = User.objects.filter(Q(email=data)|Q(username=data))
			if associated_users.exists():
				for user in associated_users:
                    
					subject = "Password Reset Requested"
                                   
					plaintext = template.loader.get_template('users/password_reset_email.txt')
					htmltemp = template.loader.get_template('users/password_reset_email.html')
                                    
					c = { 
                    "subject":'Password Reset Requested',
					"email":user.email,
                    "username":user.username,
					#'domain':'https://ibdc.dbtindia.gov.in/ibia/',
					'domain':'https://ibdc.dbt.gov.in/ibia',
					'site_name': 'ibdc',
					"uid": urlsafe_base64_encode(force_bytes(user.pk)),
					"user": user,
					'token': account_activation_token.make_token(user),
					'protocol': 'https',
					}                    
                    
					text_content = plaintext.render(c)
                    
					html_content = htmltemp.render(c)       

                    
					
					smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
					smtpserver.ehlo()
					smtpserver.starttls()
					smtpserver.ehlo()
					smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne')
                                       
					smtpserver.sendmail(email_from, user.email, text_content)
					smtpserver.close()
                    
					messages.info(request, "Password reset instructions have been sent to the email address entered.")
		                                            	
	password_reset_form = PasswordResetForm()
	return render(request=request, template_name="users/password-reset.html", context={"password_reset_form":password_reset_form})

def register(request):
    # subprocess.check_call(['C:/Users/Admin/dir.sh'])
    if request.method == 'POST':
        print('register')
        form = SignUpForm(request.POST)
        print(form.errors)
        if form.is_valid():
            print('inside')
            user = form.save() #not saving the user form initially, since the SignUpForm is not really a modelform you don't need commit=False
            user.refresh_from_db()
            user.profile.first_name = form.cleaned_data.get('first_name')
            user.profile.last_name = form.cleaned_data.get('last_name')
            user.profile.email = form.cleaned_data.get('email')
            user.profile.organization = form.cleaned_data.get('organization')
            user.profile.designation=form.cleaned_data.get('designation')
            user.profile.country_id=form.cleaned_data.get('country')
            user.profile.state_id=form.cleaned_data.get('state')
            user.profile.orcid=form.cleaned_data.get('orcid')
            
            try:
                last_object = User.objects.latest('pk')
                last_pk_value = last_object.pk
            except User.DoesNotExist:
                last_pk_value = 0  # Handle the case when there are no objects in the model

            print("Last PK value of User:", last_pk_value)
            new_pk=last_pk_value+1
            new_pk=100000+new_pk
            # try: #incase the there is no Study object in the dataset (try won't be executed)
            #     new_pk=100000+User.objects.count()+1
            # except:
            #     new_pk=100000+1
            
            ftp_username=f'IBDCI_{new_pk}'.replace(" ","_")
            print(ftp_username)
            user.profile.ftp_username=ftp_username
            ftp_password = User.objects.make_random_password()
            user.profile.ftp_password=ftp_password
            # user won't be able to login until activated
            user.is_active = False
            
            current_site = get_current_site(request)
            
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
            print("email") 
            username = form.cleaned_data.get('username')
            email_to=user.email
            print(email_to)
            domain= current_site.domain,
            uid=urlsafe_base64_encode(force_bytes(user.pk))
            token=account_activation_token.make_token(user)
            link='https://ibdc.dbt.gov.in/ibia/activate/'+uid+'/'+token+'/'
            message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+email_to+""">
MIME-Version: 1.0
Content-type: text/html
Subject: User account successfully registered at IBIA

<br/>
Dear """+username+""",
<br/>
<p>This is an automatically generated email.</p>
<p>Your new account at Indian Biological Images Archive  has been created.</p>
<p>For the submission of data to Indian Biological Images Archive you can use your specified Username and Password for logging to the portal.
A user with following details has requested for account activation:</p>

<p>Please click the following link to confirm the activation:</p>
<p>"""+link+"""</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""
            print(message)
            smtpserver.sendmail(email_from, email_to, message)
            smtpserver.close()
            print("mail send")
            user.save()
            # django-admin shell -i python
            # django-admin shell --command="import django; print(django.__version__)"
            arg1=ftp_username
            print(arg1)
            arg2=ftp_password 
            # exec(open("./dir_str.py").read())
           
            # exec(open("/home/dibyabhaba/IBDC/FTP_User/dir_str.py").read())
            
            # subprocess.check_call(['C:/Users/Admin/dir.sh'])
            messages.success(request, f'Account created for {username} and sent for approval.')
            return redirect('activation_sent')
        # else:
        #     return render(request, 'users/activation_invalid.html')
            
    else:
        form = SignUpForm()
    return render(request, 'users/register.html', {'form': form})


# def thanks_request(request):
#     return render(request, 'users/Thankyou_Registration.html')

def reason(request, uidb64, token):
    try:
        uid = force_text(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        if not user.is_active:  # If the user is not active, proceed with the rejection process
            if request.method == 'POST':
                user.is_active = False
                user.profile.reason=request.POST.get('reason')
                user.save()
                # Now you have the user object (user) and the rejection reason (reason)
                # You can perform any further actions here
                return redirect('reject_account', uidb64=uidb64, token=token)
            else:
                # form = ReasonForm()
                return render(request, 'users/reason.html')
                # return render(request, 'reason.html', {'user': user})  # Pass the user object to the template
        else:  # If the user is active, proceed with the activation process
            if request.method == 'POST':
                user.is_active = True
                user.profile.reason=request.POST.get('reason')
                user.save()
                # Handle activation process here
                return redirect('activate', uidb64=uidb64, token=token)
            else:
                # Render a template or message indicating that activation is not required
                return render(request, 'activation_not_required.html')
    else:
        # Handle invalid token or user not found
        return render(request, 'invalid_token.html')

def activation_sent(request):
    return render(request, 'users/activation_sent.html')



def activate(request, uidb64, token):
    subject = 'Account has been activated'
    message = 'Your User account for "https://ibdc.dbt.gov.in/ibia/" has been activated'

    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError):
        user = None

    #checks for the token, activates the user and sends him the success email
    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.profile.email_confirmed = True
        user.save()
        smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.ehlo()
        smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
        print("email") 
        
        email_to=user.email
        print(email_to)
        message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+email_to+""">
MIME-Version: 1.0
Content-type: text/html
Subject: Account has been activated

<br/>
Dear User,
<br/>
<p>Your IBIA user account has been activated.</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""


        print(message)
        smtpserver.sendmail(email_from, email_to, message)
        smtpserver.close()
        print("mail send")
        return render(request, 'users/activated.html')
    else:
        return render(request, 'users/activation_invalid.html')

def reject_account(request, uidb64, token):
    if request.method == 'POST':
        reason = request.POST.get('reason')
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            print('id',uid)
            user = User.objects.get(pk=uid)
            print('uesr',user)
            # uid = force_text(urlsafe_base64_decode(uidb64))
            # user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and account_activation_token.check_token(user, token):
            # Send rejection email to the user
            user.is_active = False
            user.profile.reason=request.POST.get('reason')
            user.save()
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupporta@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
            print("email") 
            reason = request.POST.get('reason')
            email_to=user.email
            print(email_to)
            message = MIMEMultipart()
            message['From'] = 'IBDC Support <ibiasupport@ibdc.rcb.res.in>'
            message['To'] = ', '.join(email_to)  # Add additional recipients
            message['Subject'] = 'IBIA Account has been Rejected'

            body = f"""<br/>
            Dear User,
            <br/>
            <p>This is an automatically generated email.</p>
            <p>Your IBIA user account has been Rejected.</p>
           
            <p>For any further assistance, kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
            <p> Reason: {reason}</p>

            <p>Regards,</p>
            <p>Team IBIA</p>
            <p>Indian Biological Data Centre </p>
            """

            message.attach(MIMEText(body, 'html'))

            print(message)
            smtpserver.sendmail('ibiasupport@ibdc.rcb.res.in', email_to, message.as_string())
            smtpserver.close()
            print("Mail sent")
#             message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
# To: To Person <"""+email_to+""">
# MIME-Version: 1.0
# Content-type: text/html
# Subject: Account has been Rejected

# <br/>
# Dear User,
# <br/>
# <p>Your IBIA user account has been Rejected.</p>

# <p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
# <p> {reason}</p>
# <p>Regards</p>
# <p>Team IBIA</p>
# <p>Indian Biological Data Centre </p>

# """


#             print(message)
#             smtpserver.sendmail(email_from, email_to, message)
#             smtpserver.close()
#             print("mail send")
            # send_mail(
            #     'Account Rejected',
            #     f'Your account request has been rejected with the following reason: {reason}',
            #     'ibiasupport@ibdc.rcb.res.in',
            #     [user.email],
            #     fail_silently=False,
            # )
            return redirect('rejection_success')
        else:
            return render(request, 'users/rejection_failure.html')
    else:
        # form = ReasonForm()
        return render(request, 'users/reason.html')
        # return render(request, 'reject_account.html')

def rejection_success(request):
    return render(request, 'users/rejection_success.html')

def resend_activation(request):
    if request.method == 'POST':
        form = ResendActivationForm(request.POST)
        print("post")
        if form.is_valid():
            email=form.data.get('registered_email')
            print("valid")
        else:
            messages.warning(request, 'Invalid data, please enter correct email.')
            print("invalid")
            return render(request, 'users/resend-activation.html', {'form': form})
        
        try:
            user=User.objects.get(email=email)
        except User.DoesNotExist:
            messages.warning(request, 'User with this email does not exist. Please enter correct email')
            return render(request, 'users/resend-activation.html', {'form': form})

        if user.is_active:
            print("active")
            messages.warning(request, 'Account is already activated for this user, kindly contact site admin if you are not able to login.')
            return render(request, 'users/resend-activation.html', {'form': form})  
        else:
            print("inactive")
            current_site = get_current_site(request)
            smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
            smtpserver.ehlo()
            smtpserver.starttls()
            smtpserver.ehlo()
            smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'dceq eddq zlqo hjne') 
            print("email") 
            username = form.cleaned_data.get('username')
            email_to=user.email
            print(email_to)
            domain= current_site.domain,
            uid=urlsafe_base64_encode(force_bytes(user.pk))
            print(uid)
            token=account_activation_token.make_token(user)
            print(token)
            link='https://ibdc.dbt.gov.in/ibia/activate/'+uid+'/'+token+'/'
            print(link)
            message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
To: To Person <"""+email_to+""">
MIME-Version: 1.0
Content-type: text/html
Subject: User account successfully registered at IBIA

<br/>
Dear User,
<br/>
<p>This is an automatically generated email.</p>
<p>Your new account at Indian Biological Images Archive IBIA, IBDC has been created.</p>
<p>For the submission of Indian Biological Images Archive to IBDC IBIA Indian Biological Images Archivee you can use your specified and password as user id for logging to the portal IBIA.
A user with following details has requested for account activation:</p>

<p>Please click the following link to confirm the activation:</p>
<p>"""+link+"""</p>

<p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
<p>Regards</p>
<p>Team IBIA</p>
<p>Indian Biological Data Centre </p>

"""

            print(message)
            smtpserver.sendmail(email_from, email_to, message)
            smtpserver.close()
            print("mail send")
            
            messages.success(request, f'Request for {user.username} has been re-sent for approval.')
            return redirect('activation_sent')      
    else:
        form = ResendActivationForm()
    return render(request, 'users/resend-activation.html', {'form': form})

#For updating the fields of the User and Profile model 
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    fields = [
        "first_name",
        "last_name",
        "email",
    ]

    model = Profile

    def form_valid(self,form):#updating user email on change of email in Profile
        user=self.request.user
        p_form=form.save(commit=False)
        user.email=p_form.email
        user.first_name=p_form.first_name
        user.last_name=p_form.last_name
        p_form.save()
        user.save()
        return super().form_valid(form)

    # Send the User Back to Their Own Page after a successful Update
    def get_success_url(self):
        return reverse(
            "profile",  #mentions the app name and the url name
        )


profile_update_view = ProfileUpdateView.as_view()


@login_required #no longer being used
def services(request):
    return render(request, 'users/services.html')

@login_required
def profile(request):
    return render(request, 'users/profile.html')

@login_required #currently not being used
def all_users(request):
    #importing all users
    userList = Profile.objects.all().order_by('-organization')
    return render(request, 'users/all_users.html',{'userList':userList})

# def send_email(request):
#     subject = f'Account activation request for {user.username}'
#     message = render_to_string('users/activation_request.txt', {
#                 'user': user,
#                 'domain': current_site.domain,
#                 'uid': urlsafe_base64_encode(force_bytes(user.pk)),
#                 'token': account_activation_token.make_token(user),
#             })
#     msg = EmailMessage('Request Callback',
#                        'Here is the message.', to=['charl@byteorbit.com'])
#     msg.send()
#     return HttpResponseRedirect('/')

def profile_update(request, pk):
    # dictionary for initial data with
    # field names as keys
    
    context ={}
 
    # fetch the object related to passed id
    obj = get_object_or_404(Profile, pk=pk)
    print (pk)
    # pass the object as instance in form
    form = UserProfileEdit(request.POST or None, instance = obj)
    
    print (pk)
    # save the data from the form and
    # redirect to detail_view
    if form.is_valid():
        doc=form.save(commit=False)
        print(request.user)
        print(type(request.user))
        doc.user=request.user
        doc.save()
        return redirect('profile')
 
    # add form dictionary to context
    context["form"] = form
 
    return render(request, "users/profile_form.html", context)

def get_states(request, country_id):
    states = State.objects.filter(country_id=country_id)
    states_data = list(states.values('id', 'statename'))
    return JsonResponse({'states': states_data})
