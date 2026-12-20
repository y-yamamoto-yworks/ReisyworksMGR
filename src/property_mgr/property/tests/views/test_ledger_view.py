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


class LedgerViewTest(TestCase):
    """
    物件台帳表示ビューのテスト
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

    def test_get_ledger_view(self):
        url = reverse(
            'property_ledger',
            args=['cc498920ea114fc2a41a8540774ad5f6'],  # B表示確認用マンション999号室
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        prop = response.context['property']
        self.assertEqual(prop.name, 'B表示確認用マンション999号室')
        self.assertEqual(prop.room_no, '999')

        equipments = response.context['equipments']
        self.assertGreater(len(equipments), 0)

        facilities = response.context['facilities']
        self.assertEqual(len(facilities), 3)
        self.assertEqual(facilities[0].facility.name, 'コンビニ')
        self.assertEqual(facilities[0].facility_name, '○○○○○○○○')
        self.assertEqual(facilities[0].distance, 180)
