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


class EditPropertyLocationLatLngViewTest(TestCase):
    """
    物件所在地緯度経度編集ビューのテスト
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

    def test_get_edit_property_location_latlng_view(self):
        url = reverse(
            'property_edit_property_location_latlng',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.context['property_location']
        self.assertEqual(data.name, 'B表示確認用分譲マンション所在地')

    def test_post_edit_property_location_latlng_view(self):
        url = reverse(
            'property_edit_property_location_latlng',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.post(
            url,
            {
                'lat': '35.0116857598',
                'lng': '135.7681499538',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '保存しました。')
