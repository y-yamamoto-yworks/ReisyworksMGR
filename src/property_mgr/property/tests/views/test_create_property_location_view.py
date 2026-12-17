"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.test import Client
from django.urls import reverse
from django.db import transaction
import warnings
import datetime


class CreatePropertyLocationViewTest(TestCase):
    """
    物件所在地作成ビューのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.client = Client()
        if transaction.get_autocommit():
            transaction.set_autocommit(False)

        response = self.client.post(
            reverse('login'),
            {'username': 't-baibai', 'password': 'guest1234', },
            follow=True
        )
        self.assertEqual(response.status_code, 200)

    def tearDown(self):
        transaction.rollback()

    def test_get_create_property_location_view(self):
        url = reverse('property_create_property_location')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_post_create_property_location_view(self):
        url = reverse('property_create_property_location')
        location_name = '所在地生成テスト' + datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        response = self.client.post(
            url,
            {
                'property_location_type': '10',
                'name': location_name,
                'postal_code': '602-0000',
                'pref': '26',
                'city': '26102',
                'town_address': 'テスト町',
                'house_no': '1-1',
                'area': '26019',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['default_name'], location_name)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '追加しました。')
