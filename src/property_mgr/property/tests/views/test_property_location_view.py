"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.test import Client
from django.urls import reverse
import warnings


class PropertyLocationViewTest(TestCase):
    """
    物件所在地ビューのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.client = Client()

        response = self.client.post(
            reverse('login'),
            {'username': 't-baibai', 'password': 'guest1234', },
            follow=True
        )
        self.assertEqual(response.status_code, 200)

    def test_get_property_location_view(self):
        url = reverse(
            'property_property_location',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_location']
        self.assertEqual(property_location.id, 7)
        self.assertEqual(property_location.name, 'B表示確認用分譲マンション所在地')
        prop = property_location.properties.first()
        self.assertEqual(prop.id, 8)
        self.assertEqual(prop.room_no, '999')
