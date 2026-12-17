"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.urls import include, path
from django.views.generic import TemplateView
from api.viewsets import *

urlpatterns = [
    path('areas/<int:city_id>', AreaViewSet.as_view({'get': 'list'}), name='api_areas'),
    path('cities/<int:pref_id>', CityViewSet.as_view({'get': 'list'}), name='api_cities'),
    path('departments/', DepartmentViewSet.as_view({'get': 'list'}), name='api_departments'),
    path('departments/<str:hint>', DepartmentViewSet.as_view({'get': 'list'}), name='api_departments_with_hint'),
    path('elementary_schools/<int:city_id>', ElementarySchoolViewSet.as_view({'get': 'list'}), name='api_elementary_schools'),
    path('junior_high_schools/<int:city_id>', JuniorHighSchoolViewSet.as_view({'get': 'list'}), name='api_junior_high_schools'),
    path('new_key/', NewKeyViewSet.as_view({'get': 'retrieve'}), name='api_new_key'),
    path('postal_code/<str:postal_code>', PostalCodeViewSet.as_view({'get': 'retrieve'}), name='api_postal_code'),
    path('prefs/', PrefViewSet.as_view({'get': 'list'}), name='api_prefs'),
    path('railways/', RailwayViewSet.as_view({'get': 'list'}), name='api_railways'),
    path('search_map_property_locations/', MapSearchPropertyLocationViewSet.as_view({'get': 'list'}), name='api_search_map_property_locations'),
    path('staffs/', StaffViewSet.as_view({'get': 'list'}), name='api_staffs'),
    path('staffs/<str:hint>', StaffViewSet.as_view({'get': 'list'}), name='api_staffs_with_hint'),
    path('stations/<int:railway_id>', StationViewSet.as_view({'get': 'list'}), name='api_stations'),

    path('', TemplateView.as_view(template_name='404.html'), name='api_index'),
]
