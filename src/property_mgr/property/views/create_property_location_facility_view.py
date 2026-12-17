"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import escape_uri_path
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import FormView

from enums.models import Facility
from property.models import PropertyLocation, PropertyLocationFacility
from property.forms import CreatePropertyLocationFacilityForm


class CreatePropertyLocationFacilityView(FormView):
    """
    物件所在地周辺施設作成ビュー
    """
    form_class = CreatePropertyLocationFacilityForm
    template_name = 'property/create_property_location_facility.html'
    success_url = reverse_lazy('property_index')

    def __init__(self, **kwargs):
        self.user = None
        self.property_location = None
        self.property_location_facility = None
        self.back_url = None
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.back_url = request.GET.get('back_url')

        property_location_oid = kwargs.get('property_location_oid')
        self.property_location = get_object_or_404(
            PropertyLocation,
            oid=property_location_oid,
            is_deleted=False
        )

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        if self.property_location_facility:
            if self.back_url and url_has_allowed_host_and_scheme(
                url=self.back_url,
                allowed_hosts={self.request.get_host()},
                require_https=self.request.is_secure(),
            ):
                return self.back_url
            return reverse_lazy(
                'property_property_location',
                kwargs={'oid': self.property_location.oid}
            ) + '?page=around_page#facility-anchor'

        return super().get_success_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property_location'] = self.property_location
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため追加できません。')
            return redirect(self.get_success_url())

        if self.request.method == 'POST':
            if self.property_location:
                facility = form.cleaned_data.get('facility')
                facility_name = form.cleaned_data.get('facility_name')
                distance = form.cleaned_data.get('distance')

                if facility:
                    data = PropertyLocationFacility()
                    data.property_location = self.property_location
                    data.facility = facility
                    data.facility_name = facility_name if facility_name else ''
                    data.distance = distance if distance is not None else 0
                    data.priority = 100

                    data.created_at = timezone.now()
                    data.created_user = self.user
                    data.updated_at = timezone.now()
                    data.updated_user = self.user

                    data.save()
                    self.property_location_facility = data
                    messages.success(self.request, '周辺施設を追加しました。')
                else:
                    messages.error(self.request, '周辺施設の指定が不正です。')
                    return self.form_invalid(form)
            else:
                raise ValueError

        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '入力内容に不備があります。')
        return super().form_invalid(form)
