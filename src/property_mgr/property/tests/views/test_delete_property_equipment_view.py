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


class DeletePropertyEquipmentViewTest(TestCase):
    """
    物件設備削除ビューのテスト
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

    def test_get_delete_property_equipment_view(self):
        url = reverse(
            'property_delete_property_equipment',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                33,                                  # クローズドキッチン
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        equipment = response.context['data']
        self.assertEqual(equipment.equipment.name, 'クローズドキッチン')

    def test_post_delete_property_equipment_view(self):
        url = reverse(
            'property_delete_property_equipment',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                33,                                  # クローズドキッチン
            ],
        )
        response = self.client.post(
            url,
            {
                'confirm': 'on',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '設備を削除しました。')
