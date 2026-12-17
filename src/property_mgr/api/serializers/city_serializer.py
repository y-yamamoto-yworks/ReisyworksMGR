"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from rest_framework import serializers
from masters.models import City
from .pref_serializer import PrefSerializer


class CitySerializer(serializers.ModelSerializer):
    pref = PrefSerializer(many=False)

    class Meta:
        model = City
        fields = (
            'id',
            'idb64',
            'name',
            'lat',
            'lng',
            'pref',
        )
