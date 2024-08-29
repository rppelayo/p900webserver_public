"""
This file demonstrates writing tests using the unittest module. These will pass
when you run "manage.py test".

Replace this with more appropriate tests for your application.
"""

import django
from django.test import TestCase
from django.urls import reverse
#from rest_framework.test import APITestCase, APIClient
#from rest_framework.views import status
from .models import EventType
#from .serializers import EventTypeSerializer


# TODO: Configure your database in settings.py and sync before running tests.

class SimpleTest(TestCase):
    """Tests for the application views."""

    if django.VERSION[:2] >= (1, 7):
        # Django 1.7 requires an explicit setup() when running tests in PTVS
        @classmethod
        def setUpClass(cls):
            django.setup()

    def test_basic_addition(self):
        """
        Tests that 1 + 1 always equals 2.
        """
        self.assertEqual(1 + 1, 2)

#class BaseViewTest(APITestCase):
#    client = APIClinet()
    
#    @staticmethod
#    def setUp(self):

#class GetAllEventTypeTest(BaseViewTest):

#    def test_get_all_eventtype(self):
        # hit the API endpoint
        
#        response = self.client.get(
            #reverse("eventtype-all", kwargs={"version": "v1"})
#            reverse("eventtype-all", kwargs={"pk": 1})
#        )
        
        #fetch data from db
        #expected = EventType.objects.all()
#        expected = EventType.objects.get(pk = 1)
#        serialized = EventTypeSerializer(expected, many=True)
#        self.assertEqual(response.data, serialized.data)
#        self.assertEqual(response.status_code, status.HTTP_200_OK)
        