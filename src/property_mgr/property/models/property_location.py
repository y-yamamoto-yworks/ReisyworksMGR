"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

import os
import datetime
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from lib.convert import *
from lib.functions import *
from users.models import User
from enums.models import Pref
from enums.models import PropertyLocationType
from enums.models import ArrivalType, RoadFrontageType
from enums.models import Direction, RoadType
from enums.models import CityPlanning, Zoning, Terrain
from masters.models import Area, City
from masters.models import ElementarySchool, JuniorHighSchool
from masters.models import Station


class PropertyLocation(models.Model):
    """
    物件所在地
    """
    id = models.AutoField(_('id'), db_column='id', primary_key=True)
    oid = models.CharField(_('oid'), db_column='oid', db_index=True, unique=True, max_length=50)
    file_oid = models.CharField(_('file_oid'), db_column='file_oid', db_index=True, unique=True, max_length=50)
    name = models.CharField(_('name'), db_column='name', max_length=100, db_index=True, null=True, blank=True)

    property_location_type = models.ForeignKey(
        PropertyLocationType,
        db_column='property_location_type_id',
        related_name='property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    hide_search_map = models.BooleanField(_('hide_search_map'), db_column='hide_search_map', db_index=True, default=False)
    postal_code = models.CharField(_('postal_code'), db_column='postal_code', max_length=10, null=True, blank=True)

    pref = models.ForeignKey(
        Pref,
        db_column='pref_id',
        related_name='property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_trading_area=True) | Q(pk=0),
    )
    city = models.ForeignKey(
        City,
        db_column='city_id',
        related_name='property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_trading_area=True, is_stopped=False) | Q(pk=0),
    )
    town_address = models.CharField(_('town_address'), db_column='town_address', max_length=255, null=True, blank=True)
    town_name = models.CharField(_('town_name'), db_column='town_name', max_length=100, null=True, blank=True)
    house_no = models.CharField(_('house_no'), db_column='house_no', max_length=100, null=True, blank=True)
    building_name = models.CharField(_('building_name'), db_column='building_name', max_length=100, db_index=True, null=True, blank=True)
    building_kana = models.CharField(_('building_kana'), db_column='building_kana', max_length=100, db_index=True, null=True, blank=True)
    building_no = models.CharField(_('building_no'), db_column='building_no', max_length=100, null=True, blank=True)
    lat = models.FloatField(_('lat'), db_column='lat', db_index=True, default=0)
    lng = models.FloatField(_('lng'), db_column='lng', db_index=True, default=0)

    area = models.ForeignKey(
        Area,
        db_column='area_id',
        related_name='property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_stopped=False) | Q(pk=0),
    )

    elementary_school = models.ForeignKey(
        ElementarySchool,
        db_column='elementary_school_id',
        related_name='property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_stopped=False) | Q(pk=0),
    )
    elementary_school_distance = models.IntegerField(_('elementary_school_distance'), db_column='elementary_school_distance', default=0)

    junior_high_school = models.ForeignKey(
        JuniorHighSchool,
        db_column='junior_high_school_id',
        related_name='property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_stopped=False) | Q(pk=0),
    )
    junior_high_school_distance = models.IntegerField(_('junior_high_school_distance'), db_column='junior_high_school_distance', default=0)

    around_comment = models.CharField(_('around_comment'), db_column='around_comment', max_length=100, null=True, blank=True)

    arrival_type1 = models.ForeignKey(
        ArrivalType,
        db_column='arrival_type_id1',
        related_name='property_locations1',
        on_delete=models.PROTECT,
        default=0,
    )
    station1 = models.ForeignKey(
        Station,
        db_column='station_id1',
        related_name='property_locations1',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_trading=True, is_stopped=False) | Q(pk=0),
    )
    station_time1 = models.IntegerField(_('station_time1'), db_column='station_time1', default=0)
    bus_stop1 = models.CharField(_('bus_stop1'), db_column='bus_stop1', max_length=50, null=True, blank=True)
    bus_stop_time1 = models.IntegerField(_('bus_stop_time1'), db_column='bus_stop_time1', default=0)

    arrival_type2 = models.ForeignKey(
        ArrivalType,
        db_column='arrival_type_id2',
        related_name='property_locations2',
        on_delete=models.PROTECT,
        default=0,
    )
    station2 = models.ForeignKey(
        Station,
        db_column='station_id2',
        related_name='property_locations2',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_trading=True, is_stopped=False) | Q(pk=0),
    )
    station_time2 = models.IntegerField(_('station_time2'), db_column='station_time2', default=0)
    bus_stop2 = models.CharField(_('bus_stop2'), db_column='bus_stop2', max_length=50, null=True, blank=True)
    bus_stop_time2 = models.IntegerField(_('bus_stop_time2'), db_column='bus_stop_time2', default=0)

    arrival_type3 = models.ForeignKey(
        ArrivalType,
        db_column='arrival_type_id3',
        related_name='property_locations3',
        on_delete=models.PROTECT,
        default=0,
    )
    station3 = models.ForeignKey(
        Station,
        db_column='station_id3',
        related_name='property_locations3',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_trading=True, is_stopped=False) | Q(pk=0),
    )
    station_time3 = models.IntegerField(_('station_time3'), db_column='station_time3', default=0)
    bus_stop3 = models.CharField(_('bus_stop3'), db_column='bus_stop3', max_length=50, null=True, blank=True)
    bus_stop_time3 = models.IntegerField(_('bus_stop_time3'), db_column='bus_stop_time3', default=0)

    other_transportation = models.CharField(_('other_transportation'), db_column='other_transportation', max_length=100, null=True, blank=True)

    road_frontage_type = models.ForeignKey(
        RoadFrontageType,
        db_column='road_frontage_type_id',
        related_name='property_locations',
        on_delete=models.PROTECT,
        default=0,
    )

    road_direction1 = models.ForeignKey(Direction, db_column='road_direction_id1', related_name='road_direction_locations1', on_delete=models.PROTECT, default=0)
    road_type1 = models.ForeignKey(RoadType, db_column='road_type_id1', related_name='road_type_locations1', on_delete=models.PROTECT, default=0)
    road_width1 = models.DecimalField(_('road_width1'), db_column='road_width1', default=0, max_digits=3, decimal_places=1)
    road_frontage1 = models.DecimalField(_('road_frontage1'), db_column='road_frontage1', default=0, max_digits=3, decimal_places=1)

    road_direction2 = models.ForeignKey(Direction, db_column='road_direction_id2', related_name='road_direction_locations2', on_delete=models.PROTECT, default=0)
    road_type2 = models.ForeignKey(RoadType, db_column='road_type_id2', related_name='road_type_locations2', on_delete=models.PROTECT, default=0)
    road_width2 = models.DecimalField(_('road_width2'), db_column='road_width2', default=0, max_digits=3, decimal_places=1)
    road_frontage2 = models.DecimalField(_('road_frontage2'), db_column='road_frontage2', default=0, max_digits=3, decimal_places=1)

    road_direction3 = models.ForeignKey(Direction, db_column='road_direction_id3', related_name='road_direction_locations3', on_delete=models.PROTECT, default=0)
    road_type3 = models.ForeignKey(RoadType, db_column='road_type_id3', related_name='road_type_locations3', on_delete=models.PROTECT, default=0)
    road_width3 = models.DecimalField(_('road_width3'), db_column='road_width3', default=0, max_digits=3, decimal_places=1)
    road_frontage3 = models.DecimalField(_('road_frontage3'), db_column='road_frontage3', default=0, max_digits=3, decimal_places=1)

    road_direction4 = models.ForeignKey(Direction, db_column='road_direction_id4', related_name='road_direction_locations4', on_delete=models.PROTECT, default=0)
    road_type4 = models.ForeignKey(RoadType, db_column='road_type_id4', related_name='road_type_locations4', on_delete=models.PROTECT, default=0)
    road_width4 = models.DecimalField(_('road_width4'), db_column='road_width4', default=0, max_digits=3, decimal_places=1)
    road_frontage4 = models.DecimalField(_('road_frontage4'), db_column='road_frontage4', default=0, max_digits=3, decimal_places=1)

    city_planning = models.ForeignKey(CityPlanning, db_column='city_planning_id', related_name='property_locations', on_delete=models.PROTECT, default=0)
    zoning = models.ForeignKey(Zoning, db_column='zoning_id', related_name='property_locations', on_delete=models.PROTECT, default=0)
    zoning_comment = models.CharField(_('zoning_comment'), db_column='zoning_comment', max_length=100, null=True, blank=True)
    special_use_district = models.CharField(_('special_use_district'), db_column='special_use_district', max_length=255, null=True, blank=True)
    other_regulation = models.CharField(_('other_regulation'), db_column='other_regulation', max_length=255, null=True, blank=True)
    building_coverage_ratio = models.DecimalField(_('building_coverage_ratio'), db_column='building_coverage_ratio', default=0, max_digits=5, decimal_places=2)
    building_coverage_ratio_comment = models.CharField(_('building_coverage_ratio_comment'), db_column='building_coverage_ratio_comment', max_length=100, null=True, blank=True)
    floor_area_ratio = models.DecimalField(_('floor_area_ratio'), db_column='floor_area_ratio', default=0, max_digits=5, decimal_places=2)
    floor_area_ratio_comment = models.CharField(_('floor_area_ratio_comment'), db_column='floor_area_ratio_comment', max_length=100, null=True, blank=True)
    terrain = models.ForeignKey(Terrain, db_column='terrain_id', related_name='property_locations', on_delete=models.PROTECT, default=0)

    property_location_note = models.TextField(_('property_location_note'), db_column='property_location_note', max_length=2000, null=True, blank=True)

    created_at = models.DateTimeField(_('created_at'), db_column='created_at', default=timezone.now)
    created_user = models.ForeignKey(
        User,
        db_column='created_user_id',
        related_name='created_property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    updated_at = models.DateTimeField(_('updated_at'), db_column='updated_at', default=timezone.now)
    updated_user = models.ForeignKey(
        User,
        db_column='updated_user_id',
        related_name='updated_property_locations',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    is_deleted = models.BooleanField(_('is_deleted'), db_column='is_deleted', db_index=True, default=False)

    class Meta:
        managed = False
        db_table = 'property_location'
        ordering = ['id']
        verbose_name = _('property_location')
        verbose_name_plural = _('property_locations')

    def __str__(self):
        return self.name or xstr(self.building_name) or xstr(self.oid)

    @classmethod
    def __get_nearest_station_text(cls, arrival_type, station, station_time, bus_stop, bus_stop_time):
        ans = None
        if station and station.id != 0:
            ans = f"{xstr(station.railway.name)} {xstr(station.name)}駅まで{xstr(arrival_type.name)}{xstr(station_time)}分"
            if xint(arrival_type.id) == 2:  # バス利用
                ans += f"（バス停 {xstr(bus_stop)}"
                if xint(bus_stop_time) > 0:
                    ans += f"まで徒歩{xstr(bus_stop_time)}分"
                ans += "）"
        return ans

    @classmethod
    def __get_road_text(cls, direction, road_type, width, frontage):
        ans = None
        if direction and direction.id != 0:
            ans = f"{direction.name}側 {road_type.name} 幅員{float_normalize(xfloat(width))}m 間口{float_normalize(xfloat(frontage))}m"
        return ans

    @property
    def idb64(self):
        return base64_decode_id(self.pk)

    @property
    def address(self):
        ans = ""
        if self.pref and self.pref.id != 0:
            ans += xstr(self.pref.name)
            if self.city and self.city.id != 0:
                ans += xstr(self.city.name)
                ans += xstr(self.town_address)
                ans += xstr(self.house_no)
                if self.building_name:
                    ans += f" {xstr(self.building_name)}"
                if self.building_no:
                    ans += f" {xstr(self.building_no)}"
        return ans

    @property
    def nearest_station1(self):
        return self.__get_nearest_station_text(self.arrival_type1, self.station1, self.station_time1, self.bus_stop1, self.bus_stop_time1)

    @property
    def nearest_station2(self):
        return self.__get_nearest_station_text(self.arrival_type2, self.station2, self.station_time2, self.bus_stop2, self.bus_stop_time2)

    @property
    def nearest_station3(self):
        return self.__get_nearest_station_text(self.arrival_type3, self.station3, self.station_time3, self.bus_stop3, self.bus_stop_time3)

    @property
    def road_text1(self):
        return self.__get_road_text(self.road_direction1, self.road_type1, self.road_width1, self.road_frontage1)

    @property
    def road_text2(self):
        return self.__get_road_text(self.road_direction2, self.road_type2, self.road_width2, self.road_frontage2)

    @property
    def road_text3(self):
        return self.__get_road_text(self.road_direction3, self.road_type3, self.road_width3, self.road_frontage3)

    @property
    def road_text4(self):
        return self.__get_road_text(self.road_direction4, self.road_type4, self.road_width4, self.road_frontage4)
