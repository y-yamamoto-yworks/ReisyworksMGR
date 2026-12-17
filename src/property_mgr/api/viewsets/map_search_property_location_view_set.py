"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.db.models import Prefetch, Q
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from api.api_helper import ApiHelper
from api.pagination import ListApiPagination
from api.serializers import MapSearchPropertyLocationSerializer
from lib.convert import *
from lib.functions import *
from lib.url_param_helper import UrlParamHelper
from property.models import Property, PropertyLocationPicture


class MapSearchPropertyLocationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    地図検索用物件所在地リスト
    """
    pagination_class = ListApiPagination
    serializer_class = MapSearchPropertyLocationSerializer

    TOP_PICTURE_TYPE_IDS = (1010, 1020, 1030)  # 土地, 建物外観, 外観パース

    @method_decorator(login_required)
    def list(self, request, *args, **kwargs):
        if not ApiHelper.check_key(request):
            raise PermissionDenied("Permission denied")

        params = request.query_params
        conditions = Q(
            is_deleted=False,
            property_location__is_deleted=False,
            property_location__hide_search_map=False,
        )

        # 緯度経度の範囲
        north = UrlParamHelper.get_float_param('north', params)
        south = UrlParamHelper.get_float_param('south', params)
        east = UrlParamHelper.get_float_param('east', params)
        west = UrlParamHelper.get_float_param('west', params)
        if north is not None:
            conditions.add(Q(property_location__lat__lte=north), Q.AND)
        if south is not None:
            conditions.add(Q(property_location__lat__gte=south), Q.AND)
        if east is not None:
            conditions.add(Q(property_location__lng__lte=east), Q.AND)
        if west is not None:
            conditions.add(Q(property_location__lng__gte=west), Q.AND)

        # 物件所在地種別
        location_types = UrlParamHelper.get_id_array_param('loc_tp', params)
        if location_types:
            conditions.add(Q(property_location__property_location_type_id__in=location_types), Q.AND)

        # 物件状況
        statuses = UrlParamHelper.get_id_array_param('status', params)
        if statuses:
            conditions.add(Q(property_status_id__in=statuses), Q.AND)

        # 媒介種別
        brokerage_types = UrlParamHelper.get_id_array_param('brk_tp', params)
        if brokerage_types:
            conditions.add(Q(brokerage_type_id__in=brokerage_types), Q.AND)

        # 物件公開種別
        publish_types = UrlParamHelper.get_id_array_param('pub', params)
        if publish_types:
            conditions.add(Q(property_publish_type_id__in=publish_types), Q.AND)

        # 価格（万円入力）
        lower_price = UrlParamHelper.get_int_param('l_prc', params)
        upper_price = UrlParamHelper.get_int_param('u_prc', params)
        if lower_price is not None and lower_price >= 1:
            conditions.add(Q(price__gte=lower_price * 10000), Q.AND)
        if upper_price is not None and upper_price >= 1:
            conditions.add(Q(price__lte=upper_price * 10000), Q.AND)

        # 築年
        lower_build_year = UrlParamHelper.get_int_param('l_bld_y', params)
        upper_build_year = UrlParamHelper.get_int_param('u_bld_y', params)
        if lower_build_year is not None and lower_build_year >= 1:
            conditions.add(Q(build_year__gte=lower_build_year), Q.AND)
        if upper_build_year is not None and upper_build_year >= 1:
            conditions.add(Q(build_year__lte=upper_build_year), Q.AND)

        # 土地面積
        lower_land_area = UrlParamHelper.get_float_param('l_la', params)
        upper_land_area = UrlParamHelper.get_float_param('u_la', params)
        if lower_land_area is not None and lower_land_area >= 1:
            conditions.add(Q(land_area__gte=lower_land_area), Q.AND)
        if upper_land_area is not None and upper_land_area >= 1:
            conditions.add(Q(land_area__lte=upper_land_area), Q.AND)

        # 居住面積（延床面積・専有面積）
        lower_living_area = UrlParamHelper.get_float_param('l_lva', params)
        upper_living_area = UrlParamHelper.get_float_param('u_lva', params)
        if (lower_living_area is not None and lower_living_area >= 1) or (
            upper_living_area is not None and upper_living_area >= 1
        ):
            floor_q = Q(total_floor_area__gt=0)
            room_q = Q(room_area__gt=0)
            if lower_living_area is not None and lower_living_area >= 1:
                floor_q &= Q(total_floor_area__gte=lower_living_area)
                room_q &= Q(room_area__gte=lower_living_area)
            if upper_living_area is not None and upper_living_area >= 1:
                floor_q &= Q(total_floor_area__lte=upper_living_area)
                room_q &= Q(room_area__lte=upper_living_area)
            conditions.add(floor_q | room_q, Q.AND)

        # 居室数
        lower_room_count = UrlParamHelper.get_int_param('l_rm', params)
        upper_room_count = UrlParamHelper.get_int_param('u_rm', params)
        if lower_room_count is not None and lower_room_count >= 1:
            conditions.add(Q(layout_type__room_count__gte=lower_room_count), Q.AND)
        if upper_room_count is not None and upper_room_count >= 1:
            conditions.add(Q(layout_type__room_count__lte=upper_room_count), Q.AND)

        # オーナーチェンジ
        if UrlParamHelper.get_bool_param('own_chg', params):
            conditions.add(Q(is_owner_change=True), Q.AND)

        # 駐車場有（売家駐車場有 / 分譲マンション駐車場有）
        if UrlParamHelper.get_bool_param('prk', params):
            conditions.add(Q(house_parking=True) | Q(condo_parking__is_attached=True), Q.AND)

        picture_prefetch = Prefetch(
            'property_location__property_location_pictures',
            queryset=PropertyLocationPicture.objects.filter(
                is_deleted=False,
                picture_type_id__in=self.TOP_PICTURE_TYPE_IDS,
            ).order_by('priority', 'id'),
            to_attr='top_pictures',
        )

        properties = (
            Property.objects.select_related(
                'property_location',
                'property_location__pref',
                'property_location__city',
                'property_location__property_location_type',
                'property_type',
                'property_status',
                'brokerage_type',
                'property_publish_type',
                'layout_type',
                'condo_parking',
            )
            .prefetch_related(picture_prefetch)
            .filter(conditions)
            .order_by('-property_location_id', '-id')
        )

        location_map = {}
        for prop in properties:
            loc = prop.property_location
            if loc.id not in location_map:
                location_map[loc.id] = {
                    'location': loc,
                    'properties': [],
                }
            location_map[loc.id]['properties'].append(prop)

        items = [self._build_location_data(entry['location'], entry['properties']) for entry in location_map.values()]

        page = self.paginate_queryset(items)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(items, many=True)
        return self.get_paginated_response(serializer.data)

    def _build_location_data(self, loc, props):
        # 代表画像（土地, 建物外観, 外観パースのうち最初のもの）
        picture_file_name = ''
        top_pictures = getattr(loc, 'top_pictures', [])
        if top_pictures:
            picture_file_name = top_pictures[0].file_name or ''

        # 価格帯
        prices = [p.price for p in props if p.price and p.price > 0]
        if prices:
            min_price = min(prices)
            max_price = max(prices)
            price_range_text = self._format_price(min_price)
            if max_price > min_price:
                price_range_text += f'～{self._format_price(max_price)}'
        else:
            price_range_text = '相談' if props else ''

        # 築年月（土地を除く）
        build_ym_list = [
            (p.build_year, p.build_month)
            for p in props
            if not p.property_type.is_land and p.build_year and p.build_year > 0
        ]
        if build_ym_list:
            min_ym = min(build_ym_list)
            max_ym = max(build_ym_list)
            build_year_month_range_text = f'{min_ym[0]}年{min_ym[1]}月'
            if max_ym > min_ym:
                build_year_month_range_text += f'～{max_ym[0]}年{max_ym[1]}月'
        else:
            build_year_month_range_text = ''

        # 土地面積帯
        land_areas = [xfloat(p.land_area) for p in props if p.land_area and xfloat(p.land_area) > 0]
        if land_areas:
            min_la = min(land_areas)
            max_la = max(land_areas)
            land_area_range_text = f'{float_normalize(min_la)}㎡'
            if max_la > min_la:
                land_area_range_text += f'～{float_normalize(max_la)}㎡'
        else:
            land_area_range_text = ''

        # 居住面積帯（延床面積・専有面積）
        living_areas = []
        for p in props:
            if p.total_floor_area and xfloat(p.total_floor_area) > 0:
                living_areas.append(xfloat(p.total_floor_area))
            if p.room_area and xfloat(p.room_area) > 0:
                living_areas.append(xfloat(p.room_area))
        if living_areas:
            min_lva = min(living_areas)
            max_lva = max(living_areas)
            living_area_range_text = f'{float_normalize(min_lva)}㎡'
            if max_lva > min_lva:
                living_area_range_text += f'～{float_normalize(max_lva)}㎡'
        else:
            living_area_range_text = ''

        # 間取種別
        layouts = []
        for p in props:
            if p.layout_type_id and p.layout_type_id not in (0, 10):
                name = p.layout_type.name
                if name and name not in layouts:
                    layouts.append(name)
        layout_types_text = '/'.join(layouts)

        # 物件状況・媒介種別・公開種別
        statuses = []
        brokerage_types = []
        publish_types = []
        for p in props:
            if p.property_status and p.property_status.name and p.property_status.name not in statuses:
                statuses.append(p.property_status.name)
            if p.brokerage_type and p.brokerage_type.name and p.brokerage_type.name not in brokerage_types:
                brokerage_types.append(p.brokerage_type.name)
            if p.property_publish_type and p.property_publish_type.name and p.property_publish_type.name not in publish_types:
                publish_types.append(p.property_publish_type.name)

        property_statuses_text = '/'.join(statuses)
        brokerage_types_text = '/'.join(brokerage_types)
        property_publish_types_text = '/'.join(publish_types)

        # オーナーチェンジ / 駐車場有
        is_owner_change = any(p.is_owner_change for p in props)
        has_parking = any(
            p.house_parking or (p.condo_parking and p.condo_parking.is_attached)
            for p in props
        )

        return {
            'oid': loc.oid,
            'name': loc.name,
            'address': loc.address,
            'file_oid': loc.file_oid,
            'lat': loc.lat,
            'lng': loc.lng,
            'property_location_type_id': loc.property_location_type_id,
            'property_location_type': loc.property_location_type,
            'picture_file_name': picture_file_name,
            'price_text': price_range_text,
            'build_year_month_text': build_year_month_range_text,
            'land_area_text': land_area_range_text,
            'living_area_text': living_area_range_text,
            'layout_types_text': layout_types_text,
            'property_statuses_text': property_statuses_text,
            'brokerage_types_text': brokerage_types_text,
            'property_publish_types_text': property_publish_types_text,
            'is_owner_change': is_owner_change,
            'has_parking': has_parking,
        }

    @staticmethod
    def _format_price(price):
        if not price or price <= 0:
            return ''
        ans = ''
        oku = price // 100000000
        man = (price % 100000000) // 10000
        yen = price % 10000
        if oku > 0:
            ans += f'{oku}億'
        if man > 0:
            ans += f'{man}万'
        if yen > 0 or not ans:
            ans += f'{yen}円'
        else:
            ans += '円'
        return ans
