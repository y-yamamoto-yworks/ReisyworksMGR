"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.test import Client
from django.test import RequestFactory
from django.urls import reverse
import warnings
from api.api_helper import ApiHelper


class ApiHelperTest(TestCase):
    """
    APIヘルパーのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')

    def test_get_key(self):
        self.assertEqual(
            ApiHelper.get_key(),
            '5fb8c4da1bf073a868966d412d6f6f8c5c5068a6ac59dfd19c3190e8eeb415a4162e9a8984991fb0c8d68948a9249feb'
        )

    def test_check_key(self):
        factory = RequestFactory()
        request_valid = factory.get('/', HTTP_X_API_KEY=ApiHelper.get_key())
        self.assertTrue(ApiHelper.check_key(request_valid))

        request_invalid = factory.get('/', HTTP_X_API_KEY='invalid_key')
        self.assertFalse(ApiHelper.check_key(request_invalid))