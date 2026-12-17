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


class EditPropertyViewTest(TestCase):
    """
    売買物件編集ビューのテスト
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

    def test_get_edit_property_view(self):
        url = reverse(
            'property_edit_property',
            args=['cc498920ea114fc2a41a8540774ad5f6'],  # B表示確認用マンション999号室
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        prop = response.context['property']
        self.assertEqual(prop.name, 'B表示確認用マンション999号室')
        self.assertEqual(prop.room_no, '999')

    def test_post_edit_property_view(self):
        url = reverse(
            'property_edit_property',
            args=['cc498920ea114fc2a41a8540774ad5f6'],  # B表示確認用マンション999号室
        )
        response = self.client.post(
            url,
            {
                'name': '物件編集テスト',
                'property_type': '30',
                'brokerage_type': '0',
                'department': '0',
                'staff': '0',
                'property_status': '100',
                'property_publish_type': '0',
                'property_condition': '0',
                'handover_type': '0',
                'price': '50000000',
                'contribution': '0',
                'commission_type': '0',
                'commission_rate': '0',
                'commission_amount': '0',
                'land_area_type': '0',
                'land_area': '0',
                'private_road_type': '0',
                'private_road_area': '0',
                'setback_type': '0',
                'setback_area': '0',
                'land_category': '0',
                'current_land_category': '0',
                'nlupa': '0',
                'land_right': '0',
                'land_condition': '0',
                'conditional_land': '0',
                'best_use': '0',
                'structure': '0',
                'build_year': '1970',
                'build_month': '1',
                'building_floors': '0',
                'building_undergrounds': '0',
                'building_rooms': '0',
                'building_permit': '0',
                'layout_type': '0',
                'western_style_room1': '0',
                'western_style_room2': '0',
                'western_style_room3': '0',
                'western_style_room4': '0',
                'western_style_room5': '0',
                'western_style_room6': '0',
                'western_style_room7': '0',
                'western_style_room8': '0',
                'western_style_room9': '0',
                'western_style_room10': '0',
                'japanese_style_room1': '0',
                'japanese_style_room2': '0',
                'japanese_style_room3': '0',
                'japanese_style_room4': '0',
                'japanese_style_room5': '0',
                'japanese_style_room6': '0',
                'japanese_style_room7': '0',
                'japanese_style_room8': '0',
                'japanese_style_room9': '0',
                'japanese_style_room10': '0',
                'kitchen_type1': '0',
                'kitchen1': '0',
                'kitchen_type2': '0',
                'kitchen2': '0',
                'kitchen_type3': '0',
                'kitchen3': '0',
                'store_room1': '0',
                'store_room2': '0',
                'store_room3': '0',
                'loft1': '0',
                'loft2': '0',
                'sun_room1': '0',
                'sun_room2': '0',
                'building_direction': '0',
                'total_floor_area': '0',
                'first_floor_area': '0',
                'second_floor_area': '0',
                'third_floor_area': '0',
                'other_floor_area': '0',
                'room_floor': '0',
                'room_direction': '0',
                'room_area_type': '0',
                'room_area': '0',
                'balcony_type': '0',
                'balcony_area': '0',
                'condo_parking': '0',
                'condo_bike_parking': '0',
                'maintenance_fee': '0',
                'reserve_fund': '0',
                'land_share_right': '0',
                'condo_management': '0',
                'condo_caretaker_type': '0',
                'sale_building_rooms': '0',
                'sale_lower_price': '0',
                'sale_upper_price': '0',
                'sale_lower_most_price_range': '0',
                'sale_upper_most_price_range': '0',
                'sale_most_price_range_rooms': '0',
                'business_use_type': '0',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        messages = list(response.context['messages'])
        self.assertEqual(str(messages[0]), '保存しました。')
        prop = response.context['property']
        self.assertEqual(prop.name, '物件編集テスト')
