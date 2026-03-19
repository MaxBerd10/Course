from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from .models import Course


class CourseAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="test", password="12345")
        self.token = Token.objects.create(user=self.user)

        self.course1 = Course.objects.create(title="Python", price=100, duration=6)
        self.course2 = Course.objects.create(title="Java", price=200, duration=8)

    def authenticate(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_get_all_courses(self):
        url = reverse('course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_filter_courses_by_price(self):
        url = reverse('course-list') + "?price=100"
        response = self.client.get(url)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Python")


    def test_search_courses(self):
        url = reverse('course-list') + "?search=Python"
        response = self.client.get(url)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Python")


    def test_ordering_courses(self):
        url = reverse('course-list') + "?ordering=price"
        response = self.client.get(url)
        self.assertEqual(response.data[0]["title"], "Python")


    def test_create_course(self):
        self.authenticate()
        url = reverse('course-list')
        data = {
            "title": "Django",
            "price": 300,
            "duration": 10
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


    def test_update_course(self):
        self.authenticate()
        url = reverse('course-detail', args=[self.course1.id])
        data = {
            "title": "Python Updated",
            "price": 150,
            "duration": 7
        }
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Python Updated")


    def test_partial_update_course(self):
        self.authenticate()
        url = reverse('course-detail', args=[self.course1.id])
        data = {"price": 120}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["price"], "120.00")


    def test_delete_course(self):
        self.authenticate()
        url = reverse('course-detail', args=[self.course1.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


    def test_authentication_required(self):
        url = reverse('course-list')
        data = {
            "title": "No Auth",
            "price": 100,
            "duration": 5
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)