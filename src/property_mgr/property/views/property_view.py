"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.utils.encoding import escape_uri_path
from django.views.generic import TemplateView

from property.models import Property
from property.models import PropertyLocation, PropertyLocationFacility, PropertyLocationPicture
from property.models import PropertyEquipment
from property.models import PropertyPicture, PropertyMovie, PropertyPanorama, PropertyFile


class PropertyView(TemplateView):
    """
    物件（売買）詳細表示
    """
    template_name = 'property/property.html'

    def __init__(self, **kwargs):
        self.user = None
        self.property = None
        self.property_location = None
        self.equipments = None
        self.pictures = None
        self.movies = None
        self.panoramas = None
        self.files = None
        self.facilities = None
        self.location_pictures = None
        self.active_page = 'main_page'
        self.back_url = None
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = request.user
        if not self.user:
            raise Http404

        self.back_url = request.GET.get('back_url')

        page = request.GET.get('page')
        if page:
            self.active_page = page
        else:
            self.active_page = 'main_page'

        oid = kwargs.get('oid')
        self.property = get_object_or_404(
            Property,
            oid=oid,
            is_deleted=False
        )

        if self.property:
            if self.property.property_location_id:
                self.property_location = PropertyLocation.objects.filter(
                    id=self.property.property_location_id,
                    is_deleted=False
                ).first()

            self.equipments = PropertyEquipment.objects.filter(
                property_item=self.property,
                is_deleted=False
            ).select_related('equipment').order_by('equipment__priority', 'id').all()

            self.pictures = PropertyPicture.objects.filter(
                property_item=self.property,
                is_deleted=False
            ).order_by('priority', 'id').all()

            self.movies = PropertyMovie.objects.filter(
                property_item=self.property,
                is_deleted=False
            ).order_by('priority', 'id').all()

            self.panoramas = PropertyPanorama.objects.filter(
                property_item=self.property,
                is_deleted=False
            ).order_by('priority', 'id').all()

            self.files = PropertyFile.objects.filter(
                property_item=self.property,
                is_deleted=False
            ).order_by('priority', 'id').all()

            if self.property_location:
                self.facilities = PropertyLocationFacility.objects.filter(
                    property_location_id=self.property_location.id,
                    is_deleted=False,
                ).order_by('priority', 'id').all()

                self.location_pictures = PropertyLocationPicture.objects.filter(
                    property_location_id=self.property_location.id,
                    is_deleted=False,
                ).order_by('priority', 'id').all()

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property'] = self.property
        context['property_location'] = self.property_location
        context['equipments'] = self.equipments
        context['pictures'] = self.pictures
        context['movies'] = self.movies
        context['panoramas'] = self.panoramas
        context['files'] = self.files
        context['facilities'] = self.facilities
        context['location_pictures'] = self.location_pictures
        context['active_page'] = self.active_page
        return context
