"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""
import uuid
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import escape_uri_path
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import FormView

from property.models import Property, PropertyLocation
from company.models import Staff
from property.forms import CreatePropertyForm


class CreatePropertyView(FormView):
    """
    物件新規作成ビュー
    """
    form_class = CreatePropertyForm
    template_name = 'property/create_property.html'
    success_url = reverse_lazy('menu_index')

    def __init__(self, **kwargs):
        self.user = None
        self.property = None
        self.property_location = None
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

    def get_initial(self):
        initial = super().get_initial()
        staff_id = 0
        department_id = 0

        if self.user and self.user.staff_id:
            staff = Staff.objects.filter(id=self.user.staff_id, is_deleted=False).first()
            if staff:
                staff_id = staff.id
                department_id = staff.department_id

        initial['staff'] = staff_id
        initial['department'] = department_id
        return initial

    def get_success_url(self):
        url = super().get_success_url()
        if self.property:
            if self.back_url and url_has_allowed_host_and_scheme(
                    url=self.back_url,
                    allowed_hosts={self.request.get_host()},
                    require_https=self.request.is_secure(),
            ):
                url = self.back_url
            else:
                url = reverse_lazy('property_property', kwargs={'oid': self.property.oid})
        return url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['property_location'] = self.property_location
        context['property'] = self.property
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため追加できません。')
        elif self.request.method == 'POST':
            if self.property_location:
                now = timezone.now()
                user_id = self.user.id

                data = Property()
                data.oid = uuid.uuid4().hex
                data.file_oid = uuid.uuid4().hex
                data.property_location_id = self.property_location.id

                data.name = form.cleaned_data['name']
                data.property_type_id = form.cleaned_data['property_type'].id
                data.property_status_id = form.cleaned_data['property_status'].id
                data.price = form.cleaned_data['price']
                data.price_comment = form.cleaned_data.get('price_comment') or ''
                data.brokerage_type_id = form.cleaned_data['brokerage_type'].id if form.cleaned_data.get('brokerage_type') else 0
                data.open_trader = form.cleaned_data.get('open_trader') or ''
                data.department_id = form.cleaned_data['department'].id if form.cleaned_data.get('department') else 0
                data.staff_id = form.cleaned_data['staff'].id if form.cleaned_data.get('staff') else 0
                data.property_publish_type_id = form.cleaned_data['property_publish_type'].id if form.cleaned_data.get('property_publish_type') else 0
                data.handover_type_id = form.cleaned_data['handover_type'].id if form.cleaned_data.get('handover_type') else 0

                data.is_registered_reins = False
                data.is_owner_change = False
                data.allow_ad = False
                data.allow_picture = False
                data.allow_posting_flyer = False
                data.is_publish_web = False
                data.allow_trader_ad = False
                data.allow_trader_portal = False
                data.allow_trader_hp = False
                data.allow_trader_paper = False
                data.allow_trader_picture = False
                data.is_terraced_house = False
                data.is_non_rebuildable = False
                data.is_non_rebuildable = False
                data.is_inspected = False
                data.house_parking = False
                data.is_deleted = False

                data.created_at = now
                data.created_user_id = user_id
                data.updated_at = now
                data.updated_user_id = user_id

                data.save()
                self.property = data
                messages.success(self.request, '追加しました。')
            else:
                raise ValueError

        return super().form_valid(form)
