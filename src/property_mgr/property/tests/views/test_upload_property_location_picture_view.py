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
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
import warnings
import os
import shutil


class UploadPropertyLocationPictureViewTest(TestCase):
    """
    物件所在地画像アップロードビューのテスト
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

    def test_get_upload_property_location_picture_view(self):
        url = reverse(
            'property_upload_property_location_picture',
            args=['a04d9ea8925f408c9cc654145de12868'],  # リスト０１土地所在地
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_location']
        self.assertEqual(property_location.name, 'リスト０１土地所在地')

    def test_post_upload_property_location_picture_view(self):
        oid = 'a04d9ea8925f408c9cc654145de12868'  # リスト０１土地所在地
        url = reverse(
            'property_upload_property_location_picture',
            args=[oid],
        )
        url += '?back_url=/property/property_location/{0}/%3Fpage=pictures_page'.format(oid)

        file_name = os.path.join(settings.MEDIA_ROOT, 'test_data', 'sample_picture.jpg')
        with open(file_name, 'rb') as f:
            upload_file = SimpleUploadedFile('sample_picture.jpg', f.read(), 'image/jpeg')

        response = self.client.post(
            url,
            {
                'picture_type': '1010',
                'image': upload_file,
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '所在地画像を追加しました。')
        property_location = response.context['property_location']
        delete_dir = os.path.join(
            settings.MEDIA_ROOT, 'public', 'property_locations', property_location.file_oid
        )
        if os.path.isdir(delete_dir):
            shutil.rmtree(delete_dir)
