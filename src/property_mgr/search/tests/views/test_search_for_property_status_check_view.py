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


class SearchForPropertyStatusCheckViewTest(TestCase):
    """
    物件確認検索ビューのテスト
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

    def _base_post_data(self):
        return {
            'is_land': 'on',
            'is_house': 'on',
            'is_condo': 'on',
            'is_business': 'on',
            'pref': '26',
            'city': '0',
            'town_name': '',
            'building_name': '',
        }

    def test_get_search_for_property_status_check_view(self):
        url = reverse('search_for_property_status_check')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['is_searched'])

    def test_post_search_for_property_status_check_view_all(self):
        url = reverse('search_for_property_status_check')
        data = self._base_post_data()
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_searched'])
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 21)

    def test_get_search_for_property_status_check_view_with_page(self):
        url = reverse('search_for_property_status_check', args=['1'])
        data = self._base_post_data()
        data['building_name'] = 'モデルマンション'
        response = self.client.get(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_searched'])
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 2)
        self.assertIn('building_name=', response.context['query_string'])

    def test_post_search_for_property_status_check_view_by_property_types(self):
        url = reverse('search_for_property_status_check')
        cases = [
            ('is_land', 'is_land', 5),
            ('is_house', 'is_house', 5),
            ('is_condo', 'is_condo', 6),
            ('is_business', 'is_business', 5),
        ]
        for active_key, attr, expected_count in cases:
            with self.subTest(property_type=active_key):
                data = self._base_post_data()
                for key in ('is_land', 'is_house', 'is_condo', 'is_business'):
                    if key != active_key:
                        data.pop(key)
                response = self.client.post(url, data, follow=True)

                self.assertEqual(response.status_code, 200)
                properties = response.context['properties']
                self.assertEqual(properties.paginator.count, expected_count)
                for prop in properties:
                    self.assertTrue(getattr(prop.property_type, attr))

    def test_post_search_for_property_status_check_view_by_city(self):
        url = reverse('search_for_property_status_check')
        data = self._base_post_data()
        data['pref'] = '26'
        data['city'] = '26102'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 21)
        for prop in properties:
            self.assertEqual(prop.property_location.city_id, 26102)

    def test_post_search_for_property_status_check_view_by_town_name(self):
        url = reverse('search_for_property_status_check')
        data = self._base_post_data()
        data['pref'] = '0'
        data['city'] = '0'
        data['town_name'] = '今出川'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 1)
        for prop in properties:
            loc = prop.property_location
            self.assertTrue(
                '今出川' in (loc.town_address or '')
                or '今出川' in (loc.town_name or '')
            )

    def test_post_search_for_property_status_check_view_by_building_name(self):
        url = reverse('search_for_property_status_check')
        data = self._base_post_data()
        data['building_name'] = 'モデルマンション'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 2)
        for prop in properties:
            self.assertIn('モデルマンション', prop.property_location.building_name or '')
