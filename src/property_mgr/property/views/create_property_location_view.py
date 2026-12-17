"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

import os
import datetime
import uuid
from abc import ABCMeta, abstractmethod
from urllib.parse import urlencode
from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.http import urlsafe_base64_decode, url_has_allowed_host_and_scheme
from django.utils.encoding import force_str, escape_uri_path
from django.utils.translation import gettext_lazy as _
from django.template.response import TemplateResponse
from django.http import HttpResponseRedirect, Http404
from django.shortcuts import redirect, render, get_object_or_404
from django.views.generic import TemplateView, FormView, UpdateView
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from dateutil.relativedelta import relativedelta
from PIL import Image
from lib.convert import *
from api.api_helper import ApiHelper
from property.forms import CreatePropertyLocationForm
from property.models import PropertyLocation


class CreatePropertyLocationView(FormView):
    """
    物件所在地作成
    """
    form_class = CreatePropertyLocationForm
    template_name = 'property/create_property_location.html'
    success_url = reverse_lazy('menu_index')

    def __init__(self, **kwargs):
        self.user = None
        self.property_location = None
        self.back_url = None

        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.back_url = request.GET.get('back_url')
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        url = super().get_success_url()
        if self.property_location:
            if self.back_url and url_has_allowed_host_and_scheme(
                    url=self.back_url,
                    allowed_hosts={self.request.get_host()},
                    require_https=self.request.is_secure(),
            ):
                url = self.back_url
            else:
                url = reverse_lazy('search_property_locations_all')
            url += "?{0}".format(urlencode((('name', self.property_location.name),), encoding='utf-8'))
        return url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property_location'] = self.property_location
        context['api_key'] = ApiHelper.get_key()
        if getattr(settings, 'DEFAULT_PREF_ID', None):
            context['default_pref_id'] = settings.DEFAULT_PREF_ID
        return context

    def form_valid(self, form):
        if getattr(settings, 'DEMO', False):
            messages.error(self.request, 'DEMOモードのため追加できません。')
        elif self.request.method in ('POST', 'PUT'):
            data = PropertyLocation()
            data.property_location_type = form.cleaned_data['property_location_type']
            data.name = form.cleaned_data['name']
            data.postal_code = form.cleaned_data.get('postal_code', '')
            data.pref = form.cleaned_data['pref']
            data.city = form.cleaned_data['city']
            data.town_address = form.cleaned_data['town_address']
            data.house_no = form.cleaned_data['house_no']
            data.area = form.cleaned_data['area']
            data.building_name = form.cleaned_data.get('building_name', '')
            data.building_kana = form.cleaned_data.get('building_kana', '')
            data.building_no = form.cleaned_data.get('building_no', '')

            data.oid = uuid.uuid4().hex
            data.file_oid = uuid.uuid4().hex
            data.hide_search_map = False
            data.is_deleted = False

            data.created_at = timezone.now()
            data.created_user = self.user
            data.updated_at = timezone.now()
            data.updated_user = self.user

            data.save()
            self.property_location = data
            messages.success(self.request, '追加しました。')

        return super().form_valid(form)
