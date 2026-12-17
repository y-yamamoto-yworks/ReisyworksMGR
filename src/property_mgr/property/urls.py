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
    path('property_location/<str:oid>/', PropertyLocationView.as_view(), name='property_property_location'),
    path('property_location/edit/<str:oid>/', EditPropertyLocationView.as_view(), name='property_edit_property_location'),
    path('property_location/edit_latlng/<str:oid>/', EditPropertyLocationLatLngView.as_view(), name='property_edit_property_location_latlng'),
    path('property_location/create', CreatePropertyLocationView.as_view(), name='property_create_property_location'),
    path('property_location/delete/<str:oid>/', DeletePropertyLocationView.as_view(), name='property_delete_property_location'),

    path('property_location/create_property_location_facility/<str:property_location_oid>', CreatePropertyLocationFacilityView.as_view(), name='property_create_property_location_facility'),
    path('property_location/edit_property_location_facility/<str:property_location_oid>/<int:id>', EditPropertyLocationFacilityView.as_view(), name='property_edit_property_location_facility'),
    path('property_location/delete_property_location_facility/<str:property_location_oid>/<int:id>', DeletePropertyLocationFacilityView.as_view(), name='property_delete_property_location_facility'),

    path('property_location/upload_property_location_picture/<str:property_location_oid>/', UploadPropertyLocationPictureView.as_view(), name='property_upload_property_location_picture'),
    path('property_location/edit_property_location_picture/<str:property_location_oid>/<int:id>', EditPropertyLocationPictureView.as_view(),  name='property_edit_property_location_picture'),
    path('property_location/delete_property_location_picture/<str:property_location_oid>/<int:id>', DeletePropertyLocationPictureView.as_view(), name='property_delete_property_location_picture'),

    path('ledger/<str:oid>', LedgerView.as_view(), name='property_ledger'),

    path('property/<str:oid>/', PropertyView.as_view(), name='property_property'),
    path('property/edit/<str:oid>/', EditPropertyView.as_view(), name='property_edit_property'),
    path('property/create/<str:property_location_oid>/', CreatePropertyView.as_view(), name='property_create_property'),
    path('property/delete/<str:oid>/', DeletePropertyView.as_view(), name='property_delete_property'),

    path('property/create_property_equipment/<str:property_oid>', CreatePropertyEquipmentView.as_view(), name='property_create_property_equipment'),
    path('property/edit_property_equipment/<str:property_oid>/<int:id>', EditPropertyEquipmentView.as_view(), name='property_edit_property_equipment'),
    path('property/delete_property_equipment/<str:property_oid>/<int:id>', DeletePropertyEquipmentView.as_view(), name='property_delete_property_equipment'),

    path('property/upload_property_file/<str:property_oid>', UploadPropertyFileView.as_view(), name='property_upload_property_file'),
    path('property/edit_property_file/<str:property_oid>/<int:id>', EditPropertyFileView.as_view(), name='property_edit_property_file'),
    path('property/delete_property_file/<str:property_oid>/<int:id>', DeletePropertyFileView.as_view(), name='property_delete_property_file'),

    path('property/upload_property_movie/<str:property_oid>', UploadPropertyMovieView.as_view(), name='property_upload_property_movie'),
    path('property/edit_property_movie/<str:property_oid>/<int:id>', EditPropertyMovieView.as_view(), name='property_edit_property_movie'),
    path('property/delete_property_movie/<str:property_oid>/<int:id>', DeletePropertyMovieView.as_view(), name='property_delete_property_movie'),

    path('property/upload_property_panorama/<str:property_oid>', UploadPropertyPanoramaView.as_view(), name='property_upload_property_panorama'),
    path('property/edit_property_panorama/<str:property_oid>/<int:id>', EditPropertyPanoramaView.as_view(), name='property_edit_property_panorama'),
    path('property/delete_property_panorama/<str:property_oid>/<int:id>', DeletePropertyPanoramaView.as_view(), name='property_delete_property_panorama'),

    path('property/upload_property_picture/<str:property_oid>', UploadPropertyPictureView.as_view(), name='property_upload_property_picture'),
    path('property/edit_property_picture/<str:property_oid>/<int:id>', EditPropertyPictureView.as_view(), name='property_edit_property_picture'),
    path('property/delete_property_picture/<str:property_oid>/<int:id>', DeletePropertyPictureView.as_view(), name='property_delete_property_picture'),

    path('', TemplateView.as_view(template_name='404.html'), name='property_index'),
]
