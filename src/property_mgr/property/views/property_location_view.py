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

from property.models import PropertyLocation
from property.models import Property
from property.models import PropertyLocationFacility
from property.models import PropertyLocationPicture

class PropertyLocationView(TemplateView):
    """
    物件所在地詳細表示
    """
    template_name = 'property/property_location.html'

    def __init__(self, **kwargs):
        self.user = None
        self.property_location = None
        self.facilities = None
        self.pictures = None
        self.properties = None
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
        self.property_location = get_object_or_404(
            PropertyLocation,
            oid=oid,
            is_deleted=False
        )

        if self.property_location:
            self.facilities = PropertyLocationFacility.objects.filter(
                property_location_id=self.property_location.id,
                is_deleted=False,
            ).order_by('priority', 'id').all()

            self.pictures = PropertyLocationPicture.objects.filter(
                property_location_id=self.property_location.id,
                is_deleted=False,
            ).order_by('priority', 'id').all()

            self.properties = Property.objects.filter(
                property_location_id=self.property_location.id,
                is_deleted=False,
            ).order_by('-property_status__is_active', '-created_at', '-id').all()

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property_location'] = self.property_location
        context['facilities'] = self.facilities
        context['pictures'] = self.pictures
        context['properties'] = self.properties
        context['active_page'] = self.active_page
        return context
