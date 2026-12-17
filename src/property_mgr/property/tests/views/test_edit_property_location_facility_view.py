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


class EditPropertyLocationFacilityViewTest(TestCase):
    """
    物件所在地周辺施設編集ビューのテスト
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

    def test_get_edit_property_location_facility_view(self):
        url = reverse(
            'property_edit_property_location_facility',
            args=[
                'a96fc085027d43eab3b41244b8cd3c4c',  # B表示確認用分譲マンション所在地
                15,                                  # コンビニ
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        facility = response.context['data']
        self.assertEqual(facility.facility.name, 'コンビニ')

    def test_post_edit_property_location_facility_view(self):
        url = reverse(
            'property_edit_property_location_facility',
            args=[
                'a96fc085027d43eab3b41244b8cd3c4c',  # B表示確認用分譲マンション所在地
                15,                                  # コンビニ
            ],
        )
        response = self.client.post(
            url,
            {
                'facility': '10',
                'facility_name': '周辺施設編集テスト',
                'distance': '1000',
                'priority': '10',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '周辺施設を保存しました。')
