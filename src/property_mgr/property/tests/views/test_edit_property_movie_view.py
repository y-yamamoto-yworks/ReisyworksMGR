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


class EditPropertyMovieViewTest(TestCase):
    """
    物件動画編集ビューのテスト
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

    def test_get_edit_property_movie_view(self):
        url = reverse(
            'property_edit_property_movie',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                8,                                   # id=8
            ],
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.context['data']
        self.assertEqual(data.movie_type.id, 2010)

    def test_post_edit_property_movie_view(self):
        url = reverse(
            'property_edit_property_movie',
            args=[
                'cc498920ea114fc2a41a8540774ad5f6',  # B表示確認用マンション999号室
                8,                                   # id=8
            ],
        )
        response = self.client.post(
            url,
            {
                'movie_type': '1010',
                'comment': '動画コメントテスト',
                'note': '動画備考テスト',
                'priority': '10',
                'is_publish_web': 'on',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '動画情報を保存しました。')
