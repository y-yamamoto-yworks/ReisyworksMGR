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


class CreatePropertyViewTest(TestCase):
    """
    物件作成ビューのテスト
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

    def test_get_create_property_view(self):
        url = reverse(
            'property_create_property',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_location']
        self.assertEqual(property_location.name, 'B表示確認用分譲マンション所在地')

    def test_post_create_property_view(self):
        url = reverse(
            'property_create_property',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.post(
            url,
            {
                'name': '物件作成テスト',
                'property_type': '30',
                'property_status': '100',
                'price': '35000000',
                'brokerage_type': '0',
                'department': '1',
                'staff': '1',
                'property_publish_type': '0',
                'handover_type': '0',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '追加しました。')
        prop = response.context['property']
        self.assertEqual(prop.name, '物件作成テスト')
