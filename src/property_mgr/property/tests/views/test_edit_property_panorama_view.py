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


class EditPropertyPanoramaViewTest(TestCase):
    """
    物件パノラマ編集ビューのテスト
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

    def test_get_edit_property_panorama_view(self):
        url = reverse(
            'property_edit_property_panorama',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                10,                                  # id=10
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.context['data']
        self.assertEqual(data.panorama_type.id, 2010)

    def test_post_edit_property_panorama_view(self):
        url = reverse(
            'property_edit_property_panorama',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                10,                                  # id=10
            ],
        )
        response = self.client.post(
            url,
            {
                'panorama_type': '1010',
                'comment': 'パノラマコメントテスト',
                'note': 'パノラマ備考テスト',
                'priority': '10',
                'is_publish_web': 'on',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), 'パノラマ情報を保存しました。')
