# from django.http import response
from django.http import response
from django.test import SimpleTestCase,TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from intro.views import dashboard
from users.models import Profile

# from intro.views import collaborators, dashboard
# Create your tests here.

class IntroAppUrlTests(SimpleTestCase): #just testing if all of the static pages on the homepage work

    def test_home_url(self):
        response=self.client.get('/')
        self.assertEqual(response.status_code,200)
        self.assertTemplateUsed(response, 'home.html')

    def test_home_url_name(self):
        response=self.client.get(reverse('index'))
        self.assertEqual(response.status_code,200)

    def test_about_url(self):
        response=self.client.get('/about.html')
        self.assertEqual(response.status_code,200)
        self.assertTemplateUsed(response, 'about.html')

    def test_about_url_name(self):
        response=self.client.get(reverse('about'))
        self.assertEqual(response.status_code,200)

    def test_collaborators_url(self):
        response=self.client.get('/collaborators.html')
        self.assertEqual(response.status_code,200)
        self.assertTemplateUsed(response,'collaborators.html')

    def test_collaborators_url_name(self):
        response=self.client.get(reverse('collaborators'))
        self.assertEqual(response.status_code,200)

    def test_datapolicy_url(self):
        response=self.client.get('/datapolicy.html')
        self.assertEqual(response.status_code,200)
        self.assertTemplateUsed(response,'datapolicy.html')

    def test_datapolicy_url_name(self):
        response=self.client.get(reverse('datapolicy'))
        self.assertEqual(response.status_code,200)

    def test_contact_url(self):
        response=self.client.get('/contact.html')
        self.assertEqual(response.status_code,200)
        self.assertTemplateUsed(response,'contact.html')

    def test_contact_url_name(self):
        response=self.client.get(reverse('contact'))
        self.assertEqual(response.status_code,200)

    def test_dashboard_url(self): #basically checking that the user cannot see the dashboard if he/she has not logged-in
        response=self.client.get('/dashboard/')
        self.assertNotEqual(response.status_code,200)
        self.assertTemplateNotUsed(response,'dashboard.html')

class IntroAppUrlLoginTests(TestCase):

    #creating and doing login for the new created user for testing the pages i.e. only visible on login
    def setUp(self):
        self.user=get_user_model().objects.create_user(
            username='testuser',
            email='test@email.com',
            password='somesecretstuff'
        )
        self.client.login(username=self.user.username, password='somesecretstuff')
    
    def test_dashboard_url(self): #checking if the dashboard is accessible after login
        response=self.client.get('/dashboard/')
        self.assertEqual(response.status_code,200)
        self.assertTemplateUsed(response,'dashboard.html')