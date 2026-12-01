from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

from .models import ProjectDb, TaskDb


# Create your tests here.
class TaskCreationTest(APITestCase):

   def setUp(self):
    self.manager = User.objects.create_user(
        username='manager1',
        password='test123'
    )
    self.client_user = User.objects.create_user(
    username='client1',
    password='test123'
    )

    # self.project = ProjectDb.objects.create(
    #     client=self.manager,
    #     project_manager=self.manager,
    #     title='Test Project',
    #     description='Testing task creation',
    #     budget=20000,
    #     start_date='2026-12-01',
    #     end_date='2026-12-20'
    # )

    self.project = ProjectDb.objects.create(
    client=self.client_user,
    project_manager=self.manager,
    title='Test Project',
    description='Testing task creation',
    budget=20000,
    start_date='2026-12-01',
    end_date='2026-12-20'
    )

    refresh = RefreshToken.for_user(self.manager)
    self.client.credentials(
    HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}'
    )

   def test_manager_can_create_task(self):

    data = {
        'project': self.project.id,
        'title': 'Create Login API',
        'description': 'Implement JWT authentication',
        'due_date': '2026-12-12'
    }

    response = self.client.post(
        '/projects/tasks/',
        data,
        format='json'
    )

    self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    self.assertEqual(TaskDb.objects.count(), 1)

   def test_client_cannot_create_task(self):

    refresh = RefreshToken.for_user(self.client_user)

    self.client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}'
    )

    data = {
        'project': self.project.id,
        'title': 'Create Login API',
        'description': 'Implement JWT authentication',
        'due_date': '2026-12-12'
    }

    response = self.client.post(
        '/projects/tasks/',
        data,
        format='json'
    )

    self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    self.assertEqual(TaskDb.objects.count(), 0)