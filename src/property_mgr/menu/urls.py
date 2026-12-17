"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.urls import include, path
from django.views.generic import TemplateView
from .views import MenuIndexView

urlpatterns = [
    path('', MenuIndexView.as_view(), name='menu_index'),
]
