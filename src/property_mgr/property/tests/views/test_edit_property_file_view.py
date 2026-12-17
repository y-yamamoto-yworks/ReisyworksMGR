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


class EditPropertyFileViewTest(TestCase):
    """
    物件ファイル編集ビューのテスト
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

    def test_get_edit_property_file_view(self):
        url = reverse(
            'property_edit_property_file',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                7,                                   # 書類○○○○○○○○
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.context['data']
        self.assertEqual(data.file_title, '書類○○○○○○○○')

    def test_post_edit_property_file_view(self):
        url = reverse(
            'property_edit_property_file',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                7,                                   # 書類○○○○○○○○
            ],
        )
        response = self.client.post(
            url,
            {
                'file_title': 'ファイル編集テスト',
                'file_type': '20',
                'comment': 'ファイルコメントテスト',
                'note': 'ファイル備考テスト',
                'priority': '10',
                'is_publish_web': 'on',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), 'ファイル情報を保存しました。')
