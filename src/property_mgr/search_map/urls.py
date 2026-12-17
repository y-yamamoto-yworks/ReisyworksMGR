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
    path('', SearchMapIndexView.as_view(), name='search_map_index'),
    path('map/', SearchMapView.as_view(), name='search_map_map'),
]
