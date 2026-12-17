"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.conf import settings
from django.test import Client
from django.urls import reverse
import json
import warnings


class SearchMapViewTest(TestCase):
    """
    物件地図検索ビューのテスト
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

    def test_get_search_map_view(self):
        url = reverse('search_map_map')
        url += '?lat=35.0309&lng=135.7580'
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(response.context['lat'], 35.0309, places=4)
        self.assertAlmostEqual(response.context['lng'], 135.7580, places=4)
        self.assertTrue(response.context['api_key'])

        # デフォルト条件（JSON）が渡されていること
        location_types = json.loads(response.context['default_location_type_ids_json'])
        statuses = json.loads(response.context['default_active_status_ids_json'])
        brokerage_types = json.loads(response.context['default_brokerage_type_ids_json'])
        publish_types = json.loads(response.context['default_property_publish_type_ids_json'])

        self.assertIn(10, location_types)
        self.assertIn(100, statuses)
        self.assertNotIn(140, statuses)  # 契約済(is_active=False)は初期選択に含まれない
        self.assertIn(110, brokerage_types)
        self.assertIn(10, publish_types)

    def test_get_search_map_view_default_latlng(self):
        url = reverse('search_map_map')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['lat'], settings.DEFAULT_LAT)
        self.assertEqual(response.context['lng'], settings.DEFAULT_LNG)

    def test_get_search_map_view_not_logged_in(self):
        self.client.logout()
        url = reverse('search_map_map')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
