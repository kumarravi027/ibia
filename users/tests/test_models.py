from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from users.models import Profile, Organization,Country

class UserProfileTests(TestCase):
    #this test is not working the way it is intended to
    #test checks if the number of users are equal to the number of Profiles (can occur when the email client gets deactivatied)
    def setUp(self):
        
        self.organization=Organization.objects.create(name='finalcountdown')
        self.country=Country.objects.create(name='finalcountdown')
        self.user1=User(
            username='testuser',
            first_name='test',
            last_name='test',
            email='test@email.com',
            password='somesecretstuff')
        self.profile1=Profile(user=self.user1)
        self.user1.profile.first_name=self.user1.first_name
        self.user1.profile.last_name=self.user1.last_name
        self.user1.profile.email=self.user1.email
        self.user1.profile.organization=self.organization
        self.user1.save()

    
    def test_user_counts(self):
        user_count=User.objects.count()
        profile_count=Profile.objects.count()
        self.assertEquals(user_count,1)
        self.assertEquals(profile_count,1)
