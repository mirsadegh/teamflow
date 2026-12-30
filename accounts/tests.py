from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

class MeEndpointTests(APITestCase):
    
    def test_me_requires_authentication(self):
        url = reverse("me")
        response = self.client.get(url)
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="student@example.com",
            password="Test-pass-123"
        )    

        self.me = reverse("me")
        self.login_url = reverse("token_obtain_pair")


    def test_authenticated_user_can_access_me(self):
        login_response = self.client.post(
            self.login_url,
            data={
                "email": self.user.email,
                "password": "Test-pass-123"
            },
            format="json"
        )
        
        self.assertEqual(
            login_response.status_code,
            status.HTTP_200_OK
        )
        
        access_token = login_response.data["access"]
        
        self.assertTrue(access_token)
        
        self.client.credentials(
            HTTP_AUTHORIZATION = f"Bearer {access_token}"
        )
        
        me_response = self.client.get(self.me)
        
        self.assertEqual(
            me_response.status_code,
            status.HTTP_200_OK
        )
        
        email = me_response.data["email"]
        
        self.assertEqual(
            email,
            self.user.email
        )
        

class LoginEndpointTests(APITestCase):
    
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="student@example.com",
            password="Test-pass-123"
        )
        self.login_url = reverse("token_obtain_pair")
        
    
    def test_login_with_wrong_password(self):
        response = self.client.post(
            self.login_url,
            data = {
                "email": self.user.email,
                "password": "wrong-pass-123"
            },
            format = "json"
            
        )
        
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
            
        )    


class RegisterEndpointTests(APITestCase):
    
    def setUp(self):
        self.register_url = reverse("register")
    
    
    def test_register_user_success(self):
        response = self.client.post(
            self.register_url,
            data= {
                "email": "newstudent@example.com",
                "password": "New-pass-123"
            },
            format = "json"
        )
        
        self.assertNotIn(
            "password",
            response.data
        )
        
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        
        user_exists = get_user_model().objects.filter(
            email="newstudent@example.com"
        ).exists()
        
        self.assertTrue(user_exists)
        
        user = get_user_model().objects.get(email="newstudent@example.com")
        
        check_pass = user.check_password("New-pass-123")
        self.assertTrue(check_pass)
        
        
        self.assertNotEqual(user.password, "New-pass-123")
        
    def test_register_with_existing_email(self):
        get_user_model().objects.create_user(
            email="student@example.com",
            password="Test-pass-123"
        )   
        
        response = self.client.post(
            self.register_url,
            data= {
                "email": "student@example.com",
                "password": "New-pass-124"
            },
            format = "json"
        )
        
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        
        user_count = get_user_model().objects.filter(
            email="student@example.com"
        ).count()
        
        self.assertEqual(
            user_count,
            1
        )
        
    

