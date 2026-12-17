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


class HideSearchMapPropertyLocationListViewTest(TestCase):
    """
    地図非表示物件所在地一覧ビューのテスト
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

    def test_get_hide_search_map_property_location_list_view(self):
        url = reverse('search_property_locations_hide_search_map')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_locations = response.context['property_locations']
        self.assertEqual(property_locations.paginator.count, 20)
        self.assertEqual(property_locations[0].name, 'リスト０１土地所在地')
        self.assertTrue(property_locations[0].hide_search_map)

    def test_post_hide_search_map_property_location_list_view_by_name(self):
        url = reverse('search_property_locations_hide_search_map')
        response = self.client.post(
            url,
            {
                'name': 'リスト０５',
                'pref': '26',
                'city': '0',
                'area': '0',
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        property_locations = response.context['property_locations']
        self.assertEqual(property_locations.paginator.count, 1)
        self.assertEqual(property_locations[0].name, 'リスト０５土地所在地')

    def test_post_hide_search_map_property_location_list_view_by_city_and_area(self):
        url = reverse('search_property_locations_hide_search_map')
        response = self.client.post(
            url,
            {
                'name': '',
                'pref': '26',
                'city': '26102',    # 京都市上京区
                'area': '26018',    # 出町・今出川
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        property_locations = response.context['property_locations']
        self.assertEqual(property_locations.paginator.count, 20)

    def test_post_hide_search_map_property_location_list_view_no_match(self):
        url = reverse('search_property_locations_hide_search_map')
        response = self.client.post(
            url,
            {
                'name': 'Aモデル',
                'pref': '26',
                'city': '0',
                'area': '0',
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('property_locations', response.context)
