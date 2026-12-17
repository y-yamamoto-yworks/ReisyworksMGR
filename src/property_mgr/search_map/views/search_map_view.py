"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

import json
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from api.api_helper import ApiHelper
from company.models import Company
from enums.models import (
    BrokerageType,
    PropertyLocationType,
    PropertyPublishType,
    PropertyStatus,
)
from lib.convert import *

class SearchMapView(TemplateView):
    """物件地図検索"""
    template_name = 'search_map/map.html'

    def __init__(self, **kwargs):
        self.user = None
        self.company = None
        self.lat = settings.DEFAULT_LAT
        self.lng = settings.DEFAULT_LNG
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.company = Company.objects.get(pk=settings.COMPANY_ID)

        if request.method == 'GET':
            lat = self.request.GET.get('lat', None)
            if lat:
                self.lat = xfloat(lat)

            lng = self.request.GET.get('lng', None)
            if lng:
                self.lng = xfloat(lng)

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['company'] = self.company
        context['api_key'] = ApiHelper.get_key()
        context['lat'] = self.lat
        context['lng'] = self.lng

        property_location_types = list(
            PropertyLocationType.objects.filter(is_stopped=False).order_by('priority', 'id')
        )
        property_statuses = list(
            PropertyStatus.objects.filter(is_stopped=False).order_by('priority', 'id')
        )
        brokerage_types = list(
            BrokerageType.objects.filter(is_stopped=False).order_by('priority', 'id')
        )
        property_publish_types = list(
            PropertyPublishType.objects.filter(is_stopped=False).order_by('priority', 'id')
        )

        context['property_location_types'] = property_location_types
        context['property_statuses'] = property_statuses
        context['brokerage_types'] = brokerage_types
        context['property_publish_types'] = property_publish_types

        context['default_location_type_ids_json'] = json.dumps([t.id for t in property_location_types])
        context['default_active_status_ids_json'] = json.dumps(
            [s.id for s in property_statuses if s.is_active]
        )
        context['default_brokerage_type_ids_json'] = json.dumps([b.id for b in brokerage_types])
        context['default_property_publish_type_ids_json'] = json.dumps(
            [p.id for p in property_publish_types]
        )

        return context
