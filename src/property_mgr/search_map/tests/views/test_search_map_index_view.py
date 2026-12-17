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


class SearchMapIndexViewTest(TestCase):
    """
    地図検索インデックスビューのテスト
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

    def test_get_search_map_index_view(self):
        url = reverse('search_map_index')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertIn('cities', response.context)
        self.assertGreater(len(response.context['cities']), 0)

    def test_get_search_map_index_view_not_logged_in(self):
        self.client.logout()
        url = reverse('search_map_index')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
