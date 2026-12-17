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


class SearchPropertyListViewTest(TestCase):
    """
    物件条件検索ビューのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.client = Client()

        response = self.client.post(
            reverse('login'),
            {'username': 't-baibai', 'password': 'guest1234', },
            follow=True
        )
        self.assertEqual(response.status_code, 200)

    def _base_post_data(self):
        return {
            'is_land': 'on',
            'is_house': 'on',
            'is_condo': 'on',
            'is_business': 'on',
            'property_statuses': ['0', '100', '110', '120', '130', '200', '400'],
            'brokerage_types': ['0', '100', '110', '120', '130', '140', '150', '200'],
            'property_publish_types': ['0', '10', '20'],
            'pref': '26',
            'city': '0',
            'area': '0',
            'town_name': '',
            'railway': '0',
            'station': '0',
            'station_time': '',
            'lower_build_year': '',
            'upper_build_year': '',
            'department': '0',
            'staff': '0',
        }

    def test_get_search_property_list_view(self):
        url = reverse('search_properties')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['is_searched'])

    def test_post_search_property_list_view_all(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_searched'])
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 21)

    def test_get_search_property_list_view_with_page(self):
        url = reverse('search_properties', args=['1'])
        data = self._base_post_data()
        data['name'] = 'Aモデル'
        response = self.client.get(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_searched'])
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 5)
        self.assertIn('name=A%E3%83%A2%E3%83%87%E3%83%AB', response.context['query_string'])

    def test_post_search_property_list_view_by_property_types(self):
        url = reverse('search_properties')
        cases = [
            ('is_house', 'is_house', 5),
            ('is_condo', 'is_condo', 6),
            ('is_business', 'is_business', 5),
        ]
        for active_key, attr, expected_count in cases:
            with self.subTest(property_type=active_key):
                data = self._base_post_data()
                for key in ('is_land', 'is_house', 'is_condo', 'is_business'):
                    if key != active_key:
                        data.pop(key)
                response = self.client.post(url, data, follow=True)

                self.assertEqual(response.status_code, 200)
                properties = response.context['properties']
                self.assertEqual(properties.paginator.count, expected_count)
                for prop in properties:
                    self.assertTrue(getattr(prop.property_type, attr))

        # すべて未選択の場合は0件
        data = self._base_post_data()
        for key in ('is_land', 'is_house', 'is_condo', 'is_business'):
            data.pop(key)
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('properties', response.context)

    def test_post_search_property_list_view_by_status(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['property_statuses'] = ['110']
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertEqual(prop.property_status_id, 110)

    def test_post_search_property_list_view_by_publish_type_other_and_empty(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['property_publish_types'] = ['20']
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 8)
        for prop in properties:
            self.assertEqual(prop.property_publish_type_id, 20)

    def test_post_search_property_list_view_by_name(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['name'] = 'Aモデル'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_searched'])
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 5)
        for prop in properties:
            self.assertTrue(
                'Aモデル' in (prop.name or '')
                or 'Aモデル' in (prop.property_location.name or '')
                or 'Aモデル' in (prop.property_location.building_name or '')
            )

    def test_post_search_property_list_view_by_city(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['pref'] = '26'
        data['city'] = '26102'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 21)
        for prop in properties:
            self.assertEqual(prop.property_location.city_id, 26102)

    def test_post_search_property_list_view_by_area(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['pref'] = '26'
        data['city'] = '26102'
        data['area'] = '26019'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 4)
        for prop in properties:
            self.assertEqual(prop.property_location.area_id, 26019)

    def test_post_search_property_list_view_by_town_name(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['pref'] = '0'
        data['city'] = '0'
        data['area'] = '0'
        data['town_name'] = '今出川'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 1)
        for prop in properties:
            loc = prop.property_location
            self.assertTrue(
                '今出川' in (loc.town_address or '')
                or '今出川' in (loc.town_name or '')
            )

    def test_post_search_property_list_view_by_station(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['railway'] = '70'
        data['station'] = '1140'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 9)
        for prop in properties:
            loc = prop.property_location
            self.assertIn(1140, [loc.station1_id, loc.station2_id, loc.station3_id])

    def test_post_search_property_list_view_by_station_and_time(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['railway'] = '70'
        data['station'] = '1210'
        data['station_time'] = '15'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 2)
        for prop in properties:
            loc = prop.property_location
            self.assertTrue(
                (loc.station1_id == 1210 and loc.arrival_type1_id == 1 and loc.station_time1 <= 15)
                or (loc.station2_id == 1210 and loc.arrival_type2_id == 1 and loc.station_time2 <= 15)
                or (loc.station3_id == 1210 and loc.arrival_type3_id == 1 and loc.station_time3 <= 15)
            )

    def test_post_search_property_list_view_by_type_land(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data.pop('is_house')
        data.pop('is_condo')
        data.pop('is_business')
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertGreaterEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertTrue(prop.property_type.is_land)

    def test_post_search_property_list_view_build_year(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['lower_build_year'] = '2000'
        data['upper_build_year'] = '2025'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertGreaterEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertGreaterEqual(prop.build_year, 2000)
            self.assertLessEqual(prop.build_year, 2025)

    def test_post_search_property_list_view_by_brokerage_type(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['brokerage_types'] = ['110', '130']
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 14)
        for prop in properties:
            self.assertIn(prop.brokerage_type_id, [110, 130])

    def test_post_search_property_list_view_by_publish_type(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['property_publish_types'] = ['10']
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertGreaterEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertEqual(prop.property_publish_type_id, 10)

    def test_post_search_property_list_view_owner_change(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['is_owner_change'] = 'on'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 3)
        for prop in properties:
            self.assertTrue(prop.is_owner_change)

    def test_post_search_property_list_view_parking(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['has_parking'] = 'on'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertGreaterEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertTrue(prop.house_parking or prop.condo_parking.is_attached)

    def test_post_search_property_list_view_price(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['lower_price'] = '3000'
        data['upper_price'] = '5000'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertGreaterEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertGreaterEqual(prop.price, 30000000)
            self.assertLessEqual(prop.price, 50000000)

    def test_post_search_property_list_view_land_area(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['lower_land_area'] = '100'
        data['upper_land_area'] = '200'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 6)
        for prop in properties:
            self.assertGreaterEqual(prop.land_area, 100)
            self.assertLessEqual(prop.land_area, 200)

    def test_post_search_property_list_view_living_area(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['lower_living_area'] = '80'
        data['upper_living_area'] = '130'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 6)
        for prop in properties:
            self.assertTrue(
                (prop.total_floor_area > 0 and 80 <= prop.total_floor_area <= 130)
                or (prop.room_area > 0 and 80 <= prop.room_area <= 130)
            )

    def test_post_search_property_list_view_room_count(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['lower_room_count'] = '4'
        data['upper_room_count'] = '5'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 4)
        for prop in properties:
            self.assertGreaterEqual(prop.layout_type.room_count, 4)
            self.assertLessEqual(prop.layout_type.room_count, 5)

    def test_post_search_property_list_view_by_seller_name(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['seller_name'] = '次郎'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertIn('次郎', prop.seller_name or '')

    def test_post_search_property_list_view_by_registered_holder_name(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['registered_holder_name'] = '花子'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 1)
        for prop in properties:
            self.assertIn('花子', prop.registered_holder_name or '')

    def test_post_search_property_list_view_by_property_no(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['property_no'] = '8888888888888'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 3)
        for prop in properties:
            self.assertIn('8888888888888', prop.property_no or '')

    def test_post_search_property_list_view_by_department(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['department'] = '1'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 21)
        for prop in properties:
            self.assertEqual(prop.department_id, 1)

        data['department'] = '2'
        response = self.client.post(url, data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('properties', response.context)

    def test_post_search_property_list_view_by_staff(self):
        url = reverse('search_properties')
        data = self._base_post_data()
        data['staff'] = '1'
        response = self.client.post(url, data, follow=True)

        self.assertEqual(response.status_code, 200)
        properties = response.context['properties']
        self.assertEqual(properties.paginator.count, 21)
        for prop in properties:
            self.assertEqual(prop.staff_id, 1)

        data['staff'] = '2'
        response = self.client.post(url, data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('properties', response.context)

