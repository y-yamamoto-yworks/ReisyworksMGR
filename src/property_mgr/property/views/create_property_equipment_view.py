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
from django.template.response import TemplateResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import escape_uri_path
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import FormView

from enums.models import Equipment, EquipmentCategory
from property.models import Property, PropertyEquipment
from property.forms import CreatePropertyEquipmentForm


class CreatePropertyEquipmentView(FormView):
    """
    物件設備作成ビュー
    """
    form_class = CreatePropertyEquipmentForm
    template_name = 'property/create_property_equipment.html'
    success_url = reverse_lazy('property_index')

    def __init__(self, **kwargs):
        self.user = None
        self.property = None
        self.property_equipment = None
        self.back_url = None
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.back_url = request.GET.get('back_url')

        property_oid = kwargs.get('property_oid')
        self.property = get_object_or_404(
            Property,
            oid=property_oid,
            is_deleted=False
        )

        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        if 'load_equipments' in self.request.POST:
            return self.get_response_for_load()
        else:
            return super().post(request, *args, **kwargs)

    def get_response_for_load(self):
        """ 設備カテゴリによる絞り込みレスポンス """
        form = CreatePropertyEquipmentForm()
        context = self.get_context_data()
        equipment_category_id = self.request.POST.get('equipment_category')
        if equipment_category_id:
            equipment_category = EquipmentCategory.objects.filter(id=equipment_category_id).first()
            if equipment_category:
                form = CreatePropertyEquipmentForm(category=equipment_category)

        context['form'] = form
        return TemplateResponse(self.request, 'property/create_property_equipment.html', context=context)

    def get_success_url(self):
        if self.back_url and url_has_allowed_host_and_scheme(
            url=self.back_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure(),
        ):
            return self.back_url
        return reverse_lazy(
            'property_property',
            kwargs={'oid': self.property.oid}
        ) + '?page=equipments_page#equipment-anchor'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property'] = self.property
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため追加できません。')
            return redirect(self.get_success_url())

        if self.request.method == 'POST':
            if self.property:
                equipment_ids = self.request.POST.getlist('equipments')
                property_equipments = PropertyEquipment.objects.filter(property_item=self.property).all()

                if len(equipment_ids) > 0:
                    for equipment_id in equipment_ids:
                        equipment = Equipment.objects.filter(pk=equipment_id).first()
                        if equipment:
                            is_exists = False
                            if property_equipments:
                                for item in property_equipments:
                                    if item.equipment_id == equipment.id:
                                        self.property_equipment = item
                                        is_exists = True
                                        # 論理削除されていた場合は復帰させる
                                        if item.is_deleted:
                                            item.is_deleted = False
                                            item.updated_at = timezone.now()
                                            item.updated_user = self.user
                                            item.save()
                                        break

                            if not is_exists:
                                data = PropertyEquipment()
                                data.equipment = equipment
                                data.property_item = self.property
                                data.priority = 100
                                data.created_at = timezone.now()
                                data.created_user = self.user
                                data.updated_at = timezone.now()
                                data.updated_user = self.user
                                data.save()
                                self.property_equipment = data

                    messages.success(self.request, '設備を追加しました。')
                else:
                    messages.error(self.request, '設備が選択されていません。')
                    return self.get_response_for_load()
            else:
                raise ValueError

        return super().form_valid(form)
