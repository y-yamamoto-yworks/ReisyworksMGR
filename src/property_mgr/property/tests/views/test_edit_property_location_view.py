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


class EditPropertyLocationViewTest(TestCase):
    """
    物件所在地編集ビューのテスト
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

    def test_get_edit_property_location_view(self):
        url = reverse(
            'property_edit_property_location',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        property_location = response.context['property_location']
        self.assertEqual(property_location.name, 'B表示確認用分譲マンション所在地')

    def test_post_edit_property_location_view(self):
        url = reverse(
            'property_edit_property_location',
            args=['a96fc085027d43eab3b41244b8cd3c4c'],  # B表示確認用分譲マンション所在地
        )
        response = self.client.post(
            url,
            {
                'name': '所在地編集テスト',
                'property_location_type': '30',
                'pref': '0',
                'city': '0',
                'area': '0',
                'elementary_school': '0',
                'elementary_school_distance': '0',
                'junior_high_school': '0',
                'junior_high_school_distance': '0',
                'arrival_type1': '0',
                'station1': '0',
                'station_time1': '0',
                'bus_stop_time1': '0',
                'arrival_type2': '0',
                'station2': '0',
                'station_time2': '0',
                'bus_stop_time2': '0',
                'arrival_type3': '0',
                'station3': '0',
                'station_time3': '0',
                'bus_stop_time3': '0',
                'road_frontage_type': '0',
                'road_direction1': '0',
                'road_type1': '0',
                'road_width1': '0',
                'road_frontage1': '0',
                'road_direction2': '0',
                'road_type2': '0',
                'road_width2': '0',
                'road_frontage2': '0',
                'road_direction3': '0',
                'road_type3': '0',
                'road_width3': '0',
                'road_frontage3': '0',
                'road_direction4': '0',
                'road_type4': '0',
                'road_width4': '0',
                'road_frontage4': '0',
                'city_planning': '0',
                'zoning': '0',
                'building_coverage_ratio': '0',
                'floor_area_ratio': '0',
                'terrain': '0',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '保存しました。')
        property_location = response.context['property_location']
        self.assertEqual(property_location.name, '所在地編集テスト')
