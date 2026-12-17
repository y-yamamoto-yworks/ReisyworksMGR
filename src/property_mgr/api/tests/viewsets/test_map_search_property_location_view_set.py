"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.test import Client
from django.urls import reverse
import warnings
from api.api_helper import ApiHelper


class MapSearchPropertyLocationViewSetTest(TestCase):
    """
    地図検索用物件所在地ビューセットのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.client = Client()

        response = self.client.post(
            reverse('login'),
            {'username': 't-baibai', 'password': 'guest1234'},
            follow=True
        )
        self.assertEqual(response.status_code, 200)

    def test_get_view_set_auth_error(self):
        url = reverse('api_search_map_property_locations')
        response_invalid = self.client.get(url, HTTP_X_API_KEY='AABBCCDDEEFF')
        self.assertEqual(response_invalid.status_code, 403)

    def test_get_view_set_bounds_and_aggregation(self):
        # Aモデル分譲マンション所在地 (id=3: lat=35.030923, lng=135.758003) のみに絞る
        url = reverse('api_search_map_property_locations')
        url += '?north=35.0310&south=35.0308&east=135.7581&west=135.7579'
        response = self.client.get(url, HTTP_X_API_KEY=ApiHelper.get_key())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

        item = response.data['list'][0]
        self.assertEqual(item['name'], 'Aモデル分譲マンション所在地')
        self.assertEqual(item['picture_file_name'], '44c00c1a67014d37b7c54670bc83ae6d.jpg')
        self.assertEqual(item['price_text'], '4980万円～5350万円')
        self.assertEqual(item['build_year_month_text'], '1998年3月')
        self.assertEqual(item['living_area_text'], '78.35㎡～81.55㎡')
        self.assertEqual(item['layout_types_text'], '3LDK/4LDK')
        self.assertEqual(item['property_statuses_text'], '有')
        self.assertEqual(item['brokerage_types_text'], '自社元付（一般）/自社元付（専任）')
        self.assertEqual(item['property_publish_types_text'], '非公開/公開')
        self.assertTrue(item['is_owner_change'])
        self.assertTrue(item['has_parking'])

    def test_get_view_set_filters(self):
        base_url = reverse('api_search_map_property_locations')

        # 物件所在地種別 (区分所有=30) + オーナーチェンジ
        response = self.client.get(
            f'{base_url}?loc_tp=30&own_chg=1',
            HTTP_X_API_KEY=ApiHelper.get_key(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['list'][0]['name'], 'Aモデル分譲マンション所在地')

        # 不明（ID: 0）のみ指定した場合に条件が有効になること
        response = self.client.get(
            f'{base_url}?loc_tp=0',
            HTTP_X_API_KEY=ApiHelper.get_key(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 0)

        # 価格・居室数・駐車場
        response = self.client.get(
            f'{base_url}?l_prc=5000&u_prc=8000&l_rm=5&prk=1',
            HTTP_X_API_KEY=ApiHelper.get_key(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['list'][0]['name'], 'Aモデル家所在地')

        # 土地面積・媒介種別・公開種別
        response = self.client.get(
            f'{base_url}?loc_tp=10&l_la=300&u_la=350&brk_tp=110&pub=10',
            HTTP_X_API_KEY=ApiHelper.get_key(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['list'][0]['name'], 'Aモデル土地所在地')

        # 築年・物件状況（該当なし）
        response = self.client.get(
            f'{base_url}?l_bld_y=2030&status=100',
            HTTP_X_API_KEY=ApiHelper.get_key(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 0)
