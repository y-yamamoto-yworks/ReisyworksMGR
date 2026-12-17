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


class EditPropertyLocationPictureViewTest(TestCase):
    """
    物件所在地画像編集ビューのテスト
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

    def test_get_edit_property_location_picture_view(self):
        url = reverse(
            'property_edit_property_location_picture',
            args=[
                'a96fc085027d43eab3b41244b8cd3c4c',  # B表示確認用分譲マンション所在地
                13,                                  # 建物外観
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.context['data']
        self.assertEqual(data.picture_type.id, 1020)

    def test_post_edit_property_location_picture_view(self):
        url = reverse(
            'property_edit_property_location_picture',
            args=[
                'a96fc085027d43eab3b41244b8cd3c4c',  # B表示確認用分譲マンション所在地
                13,                                  # 建物外観
            ],
        )
        response = self.client.post(
            url,
            {
                'picture_type': '1010',
                'priority': '10',
                'comment': '所在地画像コメントテスト',
                'note': '所在地画像備考テスト',
                'is_publish_web': 'on',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '所在地画像を保存しました。')
