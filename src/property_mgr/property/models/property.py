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
from company.models import Department, Staff
from .property_location import PropertyLocation
from enums.models import PropertyType,PropertyStatus, PropertyPublishType
from enums.models import BrokerageType, PropertyCondition, HandoverType, CommissionType
from enums.models import LandAreaType, PrivateRoadType, SetbackType, LandCategory, Nlupa
from enums.models import LandRight, LandShareRight
from enums.models import LandCondition, ConditionalLand, BestUse
from enums.models import Structure, BuildingPermit, Direction
from enums.models import LayoutType, KitchenType, RoomAreaType, BalconyType
from enums.models import CondoParking, CondoBikeParking
from enums.models import CondoManagement, CondoCaretakerType, BusinessUseType


class Property(models.Model):
    """
    売買物件
    """
    id = models.AutoField(_('id'), db_column='id', primary_key=True)
    oid = models.CharField(_('oid'), db_column='oid', db_index=True, unique=True, max_length=50)
    file_oid = models.CharField(_('file_oid'), db_column='file_oid', db_index=True, unique=True, max_length=50)

    property_location = models.ForeignKey(
        PropertyLocation,
        db_column='property_location_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )

    name = models.CharField(_('name'), db_column='name', max_length=100, db_index=True, null=True, blank=True)

    property_type = models.ForeignKey(
        PropertyType,
        db_column='property_type_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )

    brokerage_type = models.ForeignKey(
        BrokerageType,
        db_column='brokerage_type_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    open_trader = models.CharField(_('open_trader'), db_column='open_trader', max_length=100, null=True, blank=True)
    brokerage_comment = models.CharField(_('brokerage_comment'), db_column='brokerage_comment', max_length=100, null=True, blank=True)

    department = models.ForeignKey(
        Department,
        db_column='department_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_stopped=False, is_deleted=False) | Q(pk=0),
    )
    staff = models.ForeignKey(
        Staff,
        db_column='staff_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
        limit_choices_to=Q(is_stopped=False, is_deleted=False) | Q(pk=0),
    )

    property_status = models.ForeignKey(
        PropertyStatus,
        db_column='property_status_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    status_note = models.TextField(_('status_note'), db_column='status_note', max_length=2000, null=True, blank=True)

    property_publish_type = models.ForeignKey(
        PropertyPublishType,
        db_column='property_publish_type_id',
        related_name='properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )

    is_registered_reins = models.BooleanField(_('is_registered_reins'), db_column='is_registered_reins', db_index=True, default=False)
    reins_register_date = models.CharField(_('reins_register_date'), db_column='reins_register_date', max_length=10, db_index=True, null=True, blank=True)

    property_condition = models.ForeignKey(PropertyCondition, db_column='property_condition_id', related_name='properties', on_delete=models.PROTECT, default=0)
    property_condition_comment = models.CharField(_('property_condition_comment'), db_column='property_condition_comment', max_length=100, null=True, blank=True)
    is_owner_change = models.BooleanField(_('is_owner_change'), db_column='is_owner_change', db_index=True, default=False)

    handover_type = models.ForeignKey(HandoverType, db_column='handover_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    handover_comment = models.CharField(_('handover_comment'), db_column='handover_comment', max_length=100, null=True, blank=True)

    price = models.BigIntegerField(_('price'), db_column='price', db_index=True, default=0)
    price_comment = models.CharField(_('price_comment'), db_column='price_comment', max_length=100, null=True, blank=True)
    contribution = models.IntegerField(_('contribution'), db_column='contribution', default=0)
    contribution_comment = models.CharField(_('contribution_comment'), db_column='contribution_comment', max_length=100, null=True, blank=True)

    seller_name = models.CharField(_('seller_name'), db_column='seller_name', max_length=100, null=True, blank=True)
    seller_address = models.CharField(_('seller_address'), db_column='seller_address', max_length=255, null=True, blank=True)
    seller_tel1 = models.CharField(_('seller_tel1'), db_column='seller_tel1', max_length=20, null=True, blank=True)
    seller_tel2 = models.CharField(_('seller_tel2'), db_column='seller_tel2', max_length=20, null=True, blank=True)
    seller_note = models.TextField(_('seller_note'), db_column='seller_note', max_length=2000, null=True, blank=True)
    registered_holder_name = models.CharField(_('registered_holder_name'), db_column='registered_holder_name', max_length=100, null=True, blank=True)
    registered_address = models.CharField(_('registered_address'), db_column='registered_address', max_length=255, null=True, blank=True)
    property_no = models.CharField(_('property_no'), db_column='property_no', max_length=100, null=True, blank=True)
    registered_comment = models.CharField(_('registered_comment'), db_column='registered_comment', max_length=100, null=True, blank=True)

    commission_type = models.ForeignKey(CommissionType, db_column='commission_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    commission_rate = models.DecimalField(_('commission_rate'), db_column='commission_rate', default=0, max_digits=5, decimal_places=2)
    commission_amount = models.IntegerField(_('commission_amount'), db_column='commission_amount', default=0)
    special_note = models.CharField(_('special_note'), db_column='special_note', max_length=255, null=True, blank=True)
    appeal_point = models.CharField(_('appeal_point'), db_column='appeal_point', max_length=255, null=True, blank=True)
    property_note = models.TextField(_('property_note'), db_column='property_note', max_length=2000, null=True, blank=True)

    allow_ad = models.BooleanField(_('allow_ad'), db_column='allow_ad', default=False)
    allow_picture = models.BooleanField(_('allow_picture'), db_column='allow_picture', default=False)
    allow_posting_flyer = models.BooleanField(_('allow_posting_flyer'), db_column='allow_posting_flyer', default=False)
    ad_note = models.TextField(_('ad_note'), db_column='ad_note', max_length=2000, null=True, blank=True)
    is_publish_web = models.BooleanField(_('is_publish_web'), db_column='is_publish_web', db_index=True, default=False)
    web_appeal_copy = models.CharField(_('web_appeal_copy'), db_column='web_appeal_copy', max_length=100, null=True, blank=True)
    web_appeal = models.TextField(_('web_appeal'), db_column='web_appeal', max_length=2000, null=True, blank=True)
    web_note = models.TextField(_('web_note'), db_column='web_note', max_length=2000, null=True, blank=True)
    allow_trader_ad = models.BooleanField(_('allow_trader_ad'), db_column='allow_trader_ad', default=False)
    allow_trader_portal = models.BooleanField(_('allow_trader_portal'), db_column='allow_trader_portal', default=False)
    allow_trader_hp = models.BooleanField(_('allow_trader_hp'), db_column='allow_trader_hp', default=False)
    allow_trader_paper = models.BooleanField(_('allow_trader_paper'), db_column='allow_trader_paper', default=False)
    allow_trader_picture = models.BooleanField(_('allow_trader_picture'), db_column='allow_trader_picture', default=False)
    trader_ad_comment = models.CharField(_('trader_ad_comment'), db_column='trader_ad_comment', max_length=100, null=True, blank=True)

    land_area_type = models.ForeignKey(LandAreaType, db_column='land_area_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    land_area = models.DecimalField(_('land_area'), db_column='land_area', default=0, max_digits=7, decimal_places=2)
    land_area_comment = models.CharField(_('land_area_comment'), db_column='land_area_comment', max_length=100, null=True, blank=True)
    private_road_type = models.ForeignKey(PrivateRoadType, db_column='private_road_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    private_road_area = models.DecimalField(_('private_road_area'), db_column='private_road_area', default=0, max_digits=5, decimal_places=2)
    private_road_comment = models.CharField(_('private_road_comment'), db_column='private_road_comment', max_length=100, null=True, blank=True)
    setback_type = models.ForeignKey(SetbackType, db_column='setback_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    setback_area = models.DecimalField(_('setback_area'), db_column='setback_area', default=0, max_digits=5, decimal_places=2)
    setback_comment = models.CharField(_('setback_comment'), db_column='setback_comment', max_length=100, null=True, blank=True)
    land_category = models.ForeignKey(LandCategory, db_column='land_category_id', related_name='properties', on_delete=models.PROTECT, default=0)
    land_category_comment = models.CharField(_('land_category_comment'), db_column='land_category_comment', max_length=100, null=True, blank=True)
    current_land_category = models.ForeignKey(LandCategory, db_column='current_land_category_id', related_name='current_land_properties', on_delete=models.PROTECT, default=0)
    nlupa = models.ForeignKey(Nlupa, db_column='nlupa_id', related_name='properties', on_delete=models.PROTECT, default=0)
    land_right = models.ForeignKey(LandRight, db_column='land_right_id', related_name='properties', on_delete=models.PROTECT, default=0)
    land_right_comment = models.CharField(_('land_right_comment'), db_column='land_right_comment', max_length=100, null=True, blank=True)
    land_condition = models.ForeignKey(LandCondition, db_column='land_condition_id', related_name='properties', on_delete=models.PROTECT, default=0)
    land_condition_comment = models.CharField(_('land_condition_comment'), db_column='land_condition_comment', max_length=100, null=True, blank=True)
    conditional_land = models.ForeignKey(ConditionalLand, db_column='conditional_land_id', related_name='properties', on_delete=models.PROTECT, default=0)
    conditional_land_note = models.CharField(_('conditional_land_note'), db_column='conditional_land_note', max_length=255, null=True, blank=True)
    best_use = models.ForeignKey(BestUse, db_column='best_use_id', related_name='properties', on_delete=models.PROTECT, default=0)
    main_facility = models.CharField(_('main_facility'), db_column='main_facility', max_length=255, null=True, blank=True)

    structure = models.ForeignKey(Structure, db_column='structure_id', related_name='properties', on_delete=models.PROTECT, default=0)
    structure_comment = models.CharField(_('structure_comment'), db_column='structure_comment', max_length=100, null=True, blank=True)
    build_year = models.IntegerField(_('build_year'), db_column='build_year', db_index=True, default=1970)
    build_month = models.IntegerField(_('build_month'), db_column='build_month', default=1)
    building_floors = models.IntegerField(_('building_floors'), db_column='building_floors', default=0)
    building_undergrounds = models.IntegerField(_('building_undergrounds'), db_column='building_undergrounds', default=0)
    is_terraced_house = models.BooleanField(_('is_terraced_house'), db_column='is_terraced_house', default=False)
    building_rooms = models.IntegerField(_('building_rooms'), db_column='building_rooms', default=0)
    building_permit = models.ForeignKey(BuildingPermit, db_column='building_permit_id', related_name='properties', on_delete=models.PROTECT, default=0)
    building_permit_no = models.CharField(_('building_permit_no'), db_column='building_permit_no', max_length=100, null=True, blank=True)
    is_non_rebuildable = models.BooleanField(_('is_non_rebuildable'), db_column='is_non_rebuildable', default=False)
    is_inspected = models.BooleanField(_('is_inspected'), db_column='is_inspected', db_index=True, default=False)
    inspected_date = models.CharField(_('inspected_date'), db_column='inspected_date', max_length=10, db_index=True, null=True, blank=True)
    inspection_comment = models.CharField(_('inspection_comment'), db_column='inspection_comment', max_length=100, null=True, blank=True)

    layout_type = models.ForeignKey(LayoutType, db_column='layout_type_id', related_name='properties', db_index=True, on_delete=models.PROTECT, default=0)
    western_style_room1 = models.DecimalField(_('western_style_room1'), db_column='western_style_room1', default=0, max_digits=5, decimal_places=2)
    western_style_room2 = models.DecimalField(_('western_style_room2'), db_column='western_style_room2', default=0, max_digits=5, decimal_places=2)
    western_style_room3 = models.DecimalField(_('western_style_room3'), db_column='western_style_room3', default=0, max_digits=5, decimal_places=2)
    western_style_room4 = models.DecimalField(_('western_style_room4'), db_column='western_style_room4', default=0, max_digits=5, decimal_places=2)
    western_style_room5 = models.DecimalField(_('western_style_room5'), db_column='western_style_room5', default=0, max_digits=5, decimal_places=2)
    western_style_room6 = models.DecimalField(_('western_style_room6'), db_column='western_style_room6', default=0, max_digits=5, decimal_places=2)
    western_style_room7 = models.DecimalField(_('western_style_room7'), db_column='western_style_room7', default=0, max_digits=5, decimal_places=2)
    western_style_room8 = models.DecimalField(_('western_style_room8'), db_column='western_style_room8', default=0, max_digits=5, decimal_places=2)
    western_style_room9 = models.DecimalField(_('western_style_room9'), db_column='western_style_room9', default=0, max_digits=5, decimal_places=2)
    western_style_room10 = models.DecimalField(_('western_style_room10'), db_column='western_style_room10', default=0, max_digits=5, decimal_places=2)
    japanese_style_room1 = models.DecimalField(_('japanese_style_room1'), db_column='japanese_style_room1', default=0, max_digits=5, decimal_places=2)
    japanese_style_room2 = models.DecimalField(_('japanese_style_room2'), db_column='japanese_style_room2', default=0, max_digits=5, decimal_places=2)
    japanese_style_room3 = models.DecimalField(_('japanese_style_room3'), db_column='japanese_style_room3', default=0, max_digits=5, decimal_places=2)
    japanese_style_room4 = models.DecimalField(_('japanese_style_room4'), db_column='japanese_style_room4', default=0, max_digits=5, decimal_places=2)
    japanese_style_room5 = models.DecimalField(_('japanese_style_room5'), db_column='japanese_style_room5', default=0, max_digits=5, decimal_places=2)
    japanese_style_room6 = models.DecimalField(_('japanese_style_room6'), db_column='japanese_style_room6', default=0, max_digits=5, decimal_places=2)
    japanese_style_room7 = models.DecimalField(_('japanese_style_room7'), db_column='japanese_style_room7', default=0, max_digits=5, decimal_places=2)
    japanese_style_room8 = models.DecimalField(_('japanese_style_room8'), db_column='japanese_style_room8', default=0, max_digits=5, decimal_places=2)
    japanese_style_room9 = models.DecimalField(_('japanese_style_room9'), db_column='japanese_style_room9', default=0, max_digits=5, decimal_places=2)
    japanese_style_room10 = models.DecimalField(_('japanese_style_room10'), db_column='japanese_style_room10', default=0, max_digits=5, decimal_places=2)
    kitchen_type1 = models.ForeignKey(KitchenType, db_column='kitchen_type_id1', related_name='kitchen_type_properties1', on_delete=models.PROTECT, default=0)
    kitchen1 = models.DecimalField(_('kitchen1'), db_column='kitchen1', default=0, max_digits=5, decimal_places=2)
    kitchen_type2 = models.ForeignKey(KitchenType, db_column='kitchen_type_id2', related_name='kitchen_type_properties2', on_delete=models.PROTECT, default=0)
    kitchen2 = models.DecimalField(_('kitchen2'), db_column='kitchen2', default=0, max_digits=5, decimal_places=2)
    kitchen_type3 = models.ForeignKey(KitchenType, db_column='kitchen_type_id3', related_name='kitchen_type_properties3', on_delete=models.PROTECT, default=0)
    kitchen3 = models.DecimalField(_('kitchen3'), db_column='kitchen3', default=0, max_digits=5, decimal_places=2)
    store_room1 = models.DecimalField(_('store_room1'), db_column='store_room1', default=0, max_digits=5, decimal_places=2)
    store_room2 = models.DecimalField(_('store_room2'), db_column='store_room2', default=0, max_digits=5, decimal_places=2)
    store_room3 = models.DecimalField(_('store_room3'), db_column='store_room3', default=0, max_digits=5, decimal_places=2)
    loft1 = models.DecimalField(_('loft1'), db_column='loft1', default=0, max_digits=5, decimal_places=2)
    loft2 = models.DecimalField(_('loft2'), db_column='loft2', default=0, max_digits=5, decimal_places=2)
    sun_room1 = models.DecimalField(_('sun_room1'), db_column='sun_room1', default=0, max_digits=5, decimal_places=2)
    sun_room2 = models.DecimalField(_('sun_room2'), db_column='sun_room2', default=0, max_digits=5, decimal_places=2)
    layout_comment = models.CharField(_('layout_comment'), db_column='layout_comment', max_length=100, null=True, blank=True)

    building_direction = models.ForeignKey(Direction, db_column='building_direction_id', related_name='building_direction_properties', db_index=True, on_delete=models.PROTECT, default=0)
    total_floor_area = models.DecimalField(_('total_floor_area'), db_column='total_floor_area', default=0, max_digits=6, decimal_places=2)
    first_floor_area = models.DecimalField(_('first_floor_area'), db_column='first_floor_area', default=0, max_digits=5, decimal_places=2)
    second_floor_area = models.DecimalField(_('second_floor_area'), db_column='second_floor_area', default=0, max_digits=5, decimal_places=2)
    third_floor_area = models.DecimalField(_('third_floor_area'), db_column='third_floor_area', default=0, max_digits=5, decimal_places=2)
    other_floor_area = models.DecimalField(_('other_floor_area'), db_column='other_floor_area', default=0, max_digits=6, decimal_places=2)

    house_parking = models.BooleanField(_('house_parking'), db_column='house_parking', default=False)
    house_parking_comment = models.CharField(_('house_parking_comment'), db_column='house_parking_comment', max_length=100, null=True, blank=True)

    room_no = models.CharField(_('room_no'), db_column='room_no', max_length=20, db_index=True, null=True, blank=True)
    room_floor = models.IntegerField(_('room_floor'), db_column='room_floor', default=0)
    room_direction = models.ForeignKey(Direction, db_column='room_direction_id', related_name='room_direction_properties', db_index=True, on_delete=models.PROTECT, default=0)
    room_area_type = models.ForeignKey(RoomAreaType, db_column='room_area_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    room_area = models.DecimalField(_('room_area'), db_column='room_area', default=0, max_digits=5, decimal_places=2)
    balcony_type = models.ForeignKey(BalconyType, db_column='balcony_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    balcony_area = models.DecimalField(_('balcony_area'), db_column='balcony_area', default=0, max_digits=5, decimal_places=2)

    condo_parking = models.ForeignKey(CondoParking, db_column='condo_parking_id', related_name='properties', on_delete=models.PROTECT, default=0)
    condo_parking_comment = models.CharField(_('condo_parking_comment'), db_column='condo_parking_comment', max_length=100, null=True, blank=True)
    condo_bike_parking = models.ForeignKey(CondoBikeParking, db_column='condo_bike_parking_id', related_name='properties', on_delete=models.PROTECT, default=0)
    condo_bike_parking_comment = models.CharField(_('condo_bike_parking_comment'), db_column='condo_bike_parking_comment', max_length=100, null=True, blank=True)

    maintenance_fee = models.IntegerField(_('maintenance_fee'), db_column='maintenance_fee', default=0)
    maintenance_fee_comment = models.CharField(_('maintenance_fee_comment'), db_column='maintenance_fee_comment', max_length=100, null=True, blank=True)
    reserve_fund = models.IntegerField(_('reserve_fund'), db_column='reserve_fund', default=0)
    reserve_fund_comment = models.CharField(_('reserve_fund_comment'), db_column='reserve_fund_comment', max_length=100, null=True, blank=True)

    land_share_right = models.ForeignKey(LandShareRight, db_column='land_share_right_id', related_name='properties', on_delete=models.PROTECT, default=0)
    land_share_right_ratio = models.CharField(_('land_share_right_ratio'), db_column='land_share_right_ratio', max_length=50, null=True, blank=True)
    land_share_right_comment = models.CharField(_('land_share_right_comment'), db_column='land_share_right_comment', max_length=100, null=True, blank=True)

    construction_company = models.CharField(_('construction_company'), db_column='construction_company', max_length=100, null=True, blank=True)
    management_company = models.CharField(_('management_company'), db_column='management_company', max_length=100, null=True, blank=True)
    condo_management = models.ForeignKey(CondoManagement, db_column='condo_management_id', related_name='properties', on_delete=models.PROTECT, default=0)
    condo_caretaker_type = models.ForeignKey(CondoCaretakerType, db_column='condo_caretaker_type_id', related_name='properties', on_delete=models.PROTECT, default=0)
    condo_management_comment = models.CharField(_('condo_management_comment'), db_column='condo_management_comment', max_length=100, null=True, blank=True)

    sale_building_rooms = models.IntegerField(_('sale_building_rooms'), db_column='sale_building_rooms', default=0)
    sale_lower_price = models.BigIntegerField(_('sale_lower_price'), db_column='sale_lower_price', default=0)
    sale_upper_price = models.BigIntegerField(_('sale_upper_price'), db_column='sale_upper_price', default=0)
    sale_lower_most_price_range = models.BigIntegerField(_('sale_lower_most_price_range'), db_column='sale_lower_most_price_range', default=0)
    sale_upper_most_price_range = models.BigIntegerField(_('sale_upper_most_price_range'), db_column='sale_upper_most_price_range', default=0)
    sale_most_price_range_rooms = models.IntegerField(_('sale_most_price_range_rooms'), db_column='sale_most_price_range_rooms', default=0)

    business_use_type = models.ForeignKey(BusinessUseType, db_column='business_use_type_id', related_name='properties', db_index=True, on_delete=models.PROTECT, default=0)
    business_use_comment = models.CharField(_('business_use_comment'), db_column='business_use_comment', max_length=100, null=True, blank=True)
    business_use_yield_note = models.CharField(_('business_use_yield_note'), db_column='business_use_yield_note', max_length=255, null=True, blank=True)

    created_at = models.DateTimeField(_('created_at'), db_column='created_at', default=timezone.now)
    created_user = models.ForeignKey(
        User,
        db_column='created_user_id',
        related_name='created_properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    updated_at = models.DateTimeField(_('updated_at'), db_column='updated_at', default=timezone.now)
    updated_user = models.ForeignKey(
        User,
        db_column='updated_user_id',
        related_name='updated_properties',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    is_deleted = models.BooleanField(_('is_deleted'), db_column='is_deleted', db_index=True, default=False)

    class Meta:
        managed = False
        db_table = 'property'
        ordering = ['property_location_id', 'id']
        verbose_name = _('property')
        verbose_name_plural = _('properties')

    def __str__(self):
        return self.name or xstr(self.oid)

    @staticmethod
    def __add_layout_room(type_name, area, target):
        ans = target
        if area > 0:
            ans = f"{ans}×" if ans else ""
            ans += f"{type_name}{float_normalize(xfloat(area))}帖"
        return ans

    @staticmethod
    def __add_layout_space(type_name, area, target):
        ans = target
        if area > 0:
            ans = f"{ans}・" if ans else ""
            ans += f"{type_name}{float_normalize(xfloat(area))}帖"
        return ans

    @property
    def idb64(self):
        return base64_decode_id(self.pk)

    def __get_price_text(self, price):
        """ 価格の億・万円フォーマット """
        if not price or price <= 0:
            return ""

        ans = ""
        oku = price // 100000000
        man = (price % 100000000) // 10000
        yen = price % 10000

        if oku > 0:
            ans += f"{oku}億"
        if man > 0:
            ans += f"{man}万"
        if yen > 0 or not ans:
            ans += f"{yen}円"
        else:
            ans += "円"

        return ans

    @property
    def price_text(self):
        """ 売買価格のフォーマット表示 (例: 3500万円) """
        if self.price <= 0:
            return "相談"
        return self.__get_price_text(self.price)

    @property
    def land_area_text(self):
        return float_normalize(xfloat(self.land_area))

    @property
    def room_area_text(self):
        return float_normalize(xfloat(self.room_area))

    @property
    def balcony_area_text(self):
        return float_normalize(xfloat(self.balcony_area))

    @property
    def total_floor_area_text(self):
        return float_normalize(xfloat(self.total_floor_area))

    @property
    def build_year_month_text(self):
        if self.build_year > 0:
            return f"{self.build_year}年{self.build_month}月"
        return ""

    @property
    def layout_detail_text(self):
        """ 間取り構成詳細テキスト (例: 洋6帖×洋8帖 + 納戸2帖) """
        ans = None
        # 洋室
        for i in range(1, 11):
            val = getattr(self, f"western_style_room{i}", 0)
            if val > 0:
                ans = self.__add_layout_room('洋', val, ans)
        # 和室
        for i in range(1, 11):
            val = getattr(self, f"japanese_style_room{i}", 0)
            if val > 0:
                ans = self.__add_layout_room('和', val, ans)
        # キッチン
        for i in range(1, 4):
            kt = getattr(self, f"kitchen_type{i}")
            kv = getattr(self, f"kitchen{i}", 0)
            if kt and getattr(kt, 'notation', None) and kv > 0:
                ans = self.__add_layout_room(kt.notation, kv, ans)

        space = None
        # 納戸
        for i in range(1, 4):
            val = getattr(self, f"store_room{i}", 0)
            if val > 0:
                space = self.__add_layout_space('納戸', val, space)
        # ロフト
        for i in range(1, 3):
            val = getattr(self, f"loft{i}", 0)
            if val > 0:
                space = self.__add_layout_space('ロフト', val, space)
        # サンルーム
        for i in range(1, 3):
            val = getattr(self, f"sun_room{i}", 0)
            if val > 0:
                space = self.__add_layout_space('サンルーム', val, space)

        if space:
            ans = f"{ans} + {space}" if ans else space

        return ans

    @property
    def has_sale_info(self):
        """　分譲販売情報があればTrue　"""
        return (
            self.sale_building_rooms > 0
            or self.sale_lower_price > 0
            or self.sale_lower_most_price_range > 0
            or self.sale_most_price_range_rooms > 0
        )

    @property
    def sale_lower_price_text(self):
        return self.__get_price_text(self.sale_lower_price)

    @property
    def sale_upper_price_text(self):
        return self.__get_price_text(self.sale_upper_price)

    @property
    def sale_lower_most_price_range_text(self):
        return self.__get_price_text(self.sale_lower_most_price_range)

    @property
    def sale_upper_most_price_range_text(self):
        return self.__get_price_text(self.sale_upper_most_price_range)
