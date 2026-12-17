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


class AllPropertyLocationListViewTest(TestCase):
    """
    全物件所在地一覧ビューのテスト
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

    def test_get_all_property_location_list_view(self):
        url = reverse('search_property_locations_all')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_locations'][0]
        self.assertEqual(property_location.name, 'Aモデル家所在地')

    def test_get_all_property_location_list_view_with_page(self):
        url = reverse(
            'search_property_locations_all',
            args=['2'],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_locations'][0]
        self.assertEqual(property_location.name, 'リスト１１土地所在地')

    def test_post_all_property_location_list_view(self):
        url = reverse('search_property_locations_all')
        response = self.client.post(
            url,
            {
                'name': '表示確認',
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_locations'][0]
        self.assertEqual(property_location.name, 'B表示確認用家所在地')

    def test_post_all_property_location_list_view_by_building_name(self):
        url = reverse('search_property_locations_all')
        response = self.client.post(
            url,
            {
                'name': '表示確認用マンション',
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_locations'][0]
        self.assertEqual(property_location.name, 'B表示確認用分譲マンション所在地')
