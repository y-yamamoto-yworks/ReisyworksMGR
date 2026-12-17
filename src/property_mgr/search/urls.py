"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.urls import include, path
from django.views.generic import TemplateView
from .views import *

urlpatterns = [
    path('property_locations/all/', AllPropertyLocationListView.as_view(), name='search_property_locations_all'),
    path('property_locations/all/<int:page_number>', AllPropertyLocationListView.as_view(), name='search_property_locations_all'),
    path('property_locations/hide_search_map/', HideSearchMapPropertyLocationListView.as_view(), name='search_property_locations_hide_search_map'),
    path('property_locations/hide_search_map/<int:page_number>', HideSearchMapPropertyLocationListView.as_view(), name='search_property_locations_hide_search_map'),
    path('properties/', SearchPropertyListView.as_view(), name='search_properties'),
    path('properties/<int:page_number>', SearchPropertyListView.as_view(), name='search_properties'),
    path('properties/status_check/', SearchForPropertyStatusCheckView.as_view(), name='search_for_property_status_check'),
    path('properties/status_check/<int:page_number>', SearchForPropertyStatusCheckView.as_view(), name='search_for_property_status_check'),

    path('', TemplateView.as_view(template_name='404.html'), name='search_index'),
]
