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


class EditPropertyPictureViewTest(TestCase):
    """
    物件画像編集ビューのテスト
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

    def test_get_edit_property_picture_view(self):
        url = reverse(
            'property_edit_property_picture',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                24,                                  # id=24
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.context['data']
        self.assertEqual(data.picture_type.id, 2010)

    def test_post_edit_property_picture_view(self):
        url = reverse(
            'property_edit_property_picture',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                24,                                  # id=24
            ],
        )
        response = self.client.post(
            url,
            {
                'picture_type': '1010',
                'comment': '画像コメントテスト',
                'note': '画像備考テスト',
                'priority': '10',
                'is_publish_web': 'on',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '画像情報を保存しました。')
