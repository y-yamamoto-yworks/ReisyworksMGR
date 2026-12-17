"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.db import transaction
from property.models import PropertyLocation
import warnings


class PropertyLocationModelTest(TestCase):
    """
    物件所在地モデルのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.property_location = PropertyLocation.objects.get(pk=7)  # B表示確認用分譲マンション所在地

        if transaction.get_autocommit():
            transaction.set_autocommit(False)

    def tearDown(self):
        transaction.rollback()

    def test_property_location_address(self):
        self.assertEqual(
            self.property_location.address,
            '京都府京都市上京区○○○○通○○○○下る西入○○○○町999-999 表示確認用マンション A1'
        )
        self.property_location.building_no = None
        self.assertEqual(
            self.property_location.address,
            '京都府京都市上京区○○○○通○○○○下る西入○○○○町999-999 表示確認用マンション'
        )
        self.property_location.building_name = None
        self.assertEqual(
            self.property_location.address,
            '京都府京都市上京区○○○○通○○○○下る西入○○○○町999-999'
        )

    def test_property_location_nearest_stations(self):
        self.assertEqual(
            self.property_location.nearest_station1,
            '地下鉄烏丸線 今出川駅まで徒歩15分'
        )
        self.property_location.station1_id = 0
        self.assertIsNone(self.property_location.nearest_station1)

        self.assertEqual(
            self.property_location.nearest_station2,
            '京福電鉄北野線 北野白梅町駅までバス3分（バス停 ○○○○まで徒歩3分）'
        )
        self.property_location.station2_id = 0
        self.assertIsNone(self.property_location.nearest_station2)

        self.assertEqual(
            self.property_location.nearest_station3,
            '地下鉄烏丸線 鞍馬口駅までバス5分（バス停 ○○○○まで徒歩2分）'
        )
        self.property_location.station3_id = 0
        self.assertIsNone(self.property_location.nearest_station3)

    def test_property_location_road_texts(self):
        self.assertEqual(self.property_location.road_text1, '南側 公道 幅員12m 間口15m')
        self.property_location.road_direction1_id = 0
        self.assertIsNone(self.property_location.road_text1)

        self.assertEqual(self.property_location.road_text2, '西側 公道 幅員8m 間口20m')
        self.property_location.road_direction2_id = 0
        self.assertIsNone(self.property_location.road_text2)

        self.assertEqual(self.property_location.road_text3, '北側 私道 幅員4m 間口14m')
        self.property_location.road_direction3_id = 0
        self.assertIsNone(self.property_location.road_text3)

        self.assertEqual(self.property_location.road_text4, '東側 私道 幅員4m 間口18m')
        self.property_location.road_direction4_id = 0
        self.assertIsNone(self.property_location.road_text4)
