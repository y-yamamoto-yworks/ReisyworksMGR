"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from rest_framework import serializers
from enums.models import PropertyLocationType


class PropertyLocationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyLocationType
        fields = (
            'id',
            'name',
            'priority',
        )
