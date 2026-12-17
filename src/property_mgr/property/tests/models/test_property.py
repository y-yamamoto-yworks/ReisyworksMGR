"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.db import transaction
from property.models import Property
import warnings


class PropertyModelTest(TestCase):
    """
    物件モデルのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.condo = Property.objects.get(pk=8)     # B表示確認用マンション999号室
        self.house = Property.objects.get(pk=7)     # B表示確認用家
        self.business = Property.objects.get(pk=9)  # B表示確認用事業用物件

        if transaction.get_autocommit():
            transaction.set_autocommit(False)

    def tearDown(self):
        transaction.rollback()

    def test_property_price_text(self):
        self.assertEqual(self.condo.price_text, '9999万9999円')
        self.assertEqual(self.business.price_text, '99億9999万9999円')
        self.condo.price = 50000000
        self.assertEqual(self.condo.price_text, '5000万円')
        self.condo.price = 0
        self.assertEqual(self.condo.price_text, '相談')

    def test_property_area_texts(self):
        self.assertEqual(self.condo.land_area_text, '999.99')
        self.assertEqual(self.condo.room_area_text, '99.99')
        self.assertEqual(self.condo.balcony_area_text, '9.99')
        self.assertEqual(self.house.total_floor_area_text, '999.99')

    def test_property_build_year_month_text(self):
        self.assertEqual(self.condo.build_year_month_text, '2014年10月')
        self.condo.build_year = 0
        self.assertEqual(self.condo.build_year_month_text, '')

    def test_property_layout_detail_text(self):
        self.assertEqual(
            self.condo.layout_detail_text,
            '洋10.52帖×洋6.55帖×和8帖×和4.5帖×LDK15.66帖 + 納戸4.5帖'
        )

    def test_property_has_sale_info(self):
        target_fields = [
            'sale_building_rooms',
            'sale_lower_price',
            'sale_lower_most_price_range',
            'sale_most_price_range_rooms',
        ]

        for field in target_fields:
            setattr(self.condo, field, 0)
        self.assertFalse(self.condo.has_sale_info)

        for field in target_fields:
            with self.subTest(field=field):
                for f in target_fields:
                    setattr(self.condo, f, 0)
                setattr(self.condo, field, 1)
                self.assertTrue(self.condo.has_sale_info)

    def test_property_sale_price_texts(self):
        self.condo.sale_lower_price = 35000000
        self.condo.sale_upper_price = 120500000
        self.condo.sale_lower_most_price_range = 42000000
        self.condo.sale_upper_most_price_range = 48000000

        self.assertEqual(self.condo.sale_lower_price_text, '3500万円')
        self.assertEqual(self.condo.sale_upper_price_text, '1億2050万円')
        self.assertEqual(self.condo.sale_lower_most_price_range_text, '4200万円')
        self.assertEqual(self.condo.sale_upper_most_price_range_text, '4800万円')

        self.condo.sale_lower_price = 0
        self.assertEqual(self.condo.sale_lower_price_text, '')
