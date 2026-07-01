from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from users.forms import SignUpForm
from users.models import Profile, Organization,Country
from django.test import Client

# class UserProfileTests(TestCase):
#     #this test is not working the way it is intended to
#     #test checks if the number of users are equal to the number of Profiles (can occur when the email client gets deactivatied)
#     def setUp(self):
#         self.organization=Organization.objects.create(name='finalcountdown')
#         self.username='testuser',
#         self.first_name='test',
#         self.last_name='test',
#         self.email='test@email.com',
#         self.password='somesecretstuff1234'

#     def test_signupform_submits(self):

#         form_data={
#             'username':self.username,
#             'email':self.email,
#             'first_name':self.first_name,
#             'last_name':self.last_name,
#             'organization':self.organization,
#             'designation':Profile.Designation.UNSPECIFIED,
#             'password1':self.password,
#             'password2':self.password,
#         }
#         c=Client()
#         response=c.post(reverse('register'), data=form_data)

#         #TRY validating the form using the inbuilt django Client 
#         # from django.test import Client
#         # c = Client()
#         # response = c.post('/login/', {'username': 'john', 'password': 'smith'})
#         # response.status_code

#         # response = c.get('/customer/details/')
#         # response.content

#         # signup_form=SignUpForm(data=form_data)
#         # users=get_user_model().objects.count()
#         # profiles=Profile.objects.count()
#         # self.assertTrue(signup_form.is_valid())
#         print(response)
#         self.assertEqual(response.status_code,200)
#         self.assertTemplateUsed(response,'dashboard.html')
#         # self.assertEqual(User.objects.count(),1)
#         # self.assertEqual(profiles,1)

