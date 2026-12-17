"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from rest_framework import serializers
from .property_location_type_serializer import PropertyLocationTypeSerializer


class MapSearchPropertyLocationSerializer(serializers.Serializer):
    """地図検索用物件所在地シリアライザ"""
    oid = serializers.CharField()
    name = serializers.CharField(allow_null=True, allow_blank=True)
    address = serializers.CharField(allow_null=True, allow_blank=True)
    file_oid = serializers.CharField()
    lat = serializers.FloatField()
    lng = serializers.FloatField()
    property_location_type_id = serializers.IntegerField()
    property_location_type = PropertyLocationTypeSerializer(many=False)
    picture_file_name = serializers.CharField(allow_null=True, allow_blank=True)
    price_text = serializers.CharField(allow_blank=True)
    build_year_month_text = serializers.CharField(allow_blank=True)
    land_area_text = serializers.CharField(allow_blank=True)
    living_area_text = serializers.CharField(allow_blank=True)
    layout_types_text = serializers.CharField(allow_blank=True)
    property_statuses_text = serializers.CharField(allow_blank=True)
    brokerage_types_text = serializers.CharField(allow_blank=True)
    property_publish_types_text = serializers.CharField(allow_blank=True)
    is_owner_change = serializers.BooleanField()
    has_parking = serializers.BooleanField()
