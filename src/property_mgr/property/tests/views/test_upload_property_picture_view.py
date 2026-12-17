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


class UploadPropertyPictureViewTest(TestCase):
    """
    物件画像アップロードビューのテスト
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

    def test_get_upload_property_picture_view(self):
        url = reverse(
            'property_upload_property_picture',
            args=['12d2a2c39a0d4c1d870bc68298527110'],  # サンプル１土地
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        prop = response.context['property']
        self.assertEqual(prop.name, 'サンプル１土地')

    def test_post_upload_property_picture_view(self):
        oid = '12d2a2c39a0d4c1d870bc68298527110'  # サンプル１土地
        url = reverse(
            'property_upload_property_picture',
            args=[oid],
        )
        url += '?back_url=/property/property/{0}/%3Fpage=pictures_page%23picture-anchor'.format(oid)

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
        self.assertEqual(str(messages[0]), '画像を追加しました。')

        prop = response.context['property']
        uploaded = prop.property_pictures.order_by('-id').first()
        if uploaded:
            base_dir = os.path.join(
                settings.MEDIA_ROOT, 'public', 'property_locations', prop.property_location.file_oid
            )
            for sub in ('pictures', 'thumbnails'):
                path = os.path.join(base_dir, sub, uploaded.file_name)
                if os.path.isfile(path):
                    os.remove(path)
