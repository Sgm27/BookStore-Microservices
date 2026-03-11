from django.test import TestCase
from rest_framework.test import APIClient
from .models import Staff


class StaffAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff_data = {'name': 'John', 'email': 'john@test.com', 'role': 'staff'}

    def test_create_staff(self):
        response = self.client.post('/staff/', self.staff_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['name'], 'John')

    def test_list_staff(self):
        Staff.objects.create(**self.staff_data)
        response = self.client.get('/staff/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_get_staff_detail(self):
        staff = Staff.objects.create(**self.staff_data)
        response = self.client.get(f'/staff/{staff.id}/')
        self.assertEqual(response.status_code, 200)

    def test_update_staff(self):
        staff = Staff.objects.create(**self.staff_data)
        response = self.client.put(f'/staff/{staff.id}/', {'name': 'Jane'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Jane')

    def test_soft_delete_staff(self):
        staff = Staff.objects.create(**self.staff_data)
        response = self.client.delete(f'/staff/{staff.id}/')
        self.assertEqual(response.status_code, 204)
        staff.refresh_from_db()
        self.assertFalse(staff.is_active)

    def test_staff_not_found(self):
        response = self.client.get('/staff/999/')
        self.assertEqual(response.status_code, 404)
