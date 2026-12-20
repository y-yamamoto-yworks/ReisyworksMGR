"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from company.models import Company
from property.models import Property
from property.models import PropertyLocationFacility, PropertyEquipment
from property.models import PropertyLocationPicture, PropertyPicture


class LedgerView(TemplateView):
    """
    物件台帳表示ビュー
    """
    template_name = 'property/ledger.html'

    TOP_PICTURE_TYPE_IDS = (2010, 2011, 1010, 1020, 1030)  # 間取図, フロア図, 土地, 建物外観, 外観パース

    def __init__(self, **kwargs):
        self.user = None
        self.company = None
        self.property = None
        self.property_location = None
        self.property_pictures = None
        self.property_location_pictures = None
        self.pictures = []
        self.equipments = []
        self.facilities = []
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.company = Company.objects.filter(is_default=True).first() or Company.objects.first()

        oid = kwargs.get('oid')
        self.property = get_object_or_404(Property, oid=oid, is_deleted=False)

        if self.property:
            self.property_location = self.property.property_location

            self.property_pictures = list(
                PropertyPicture.objects.filter(
                    property_item=self.property,
                    is_publish_web=True,
                    is_deleted=False,
                ).order_by('priority', 'id').all()
            )

            self.equipments = list(
                PropertyEquipment.objects.filter(
                    property_item=self.property,
                    is_deleted=False,
                    equipment__isnull=False,
                )
                .select_related('equipment')
                .order_by('priority', 'equipment__priority', 'id')
            )

            if self.property_location:
                self.property_location_pictures = list(
                    PropertyLocationPicture.objects.filter(
                        property_location=self.property_location,
                        is_publish_web=True,
                        is_deleted=False,
                    ).order_by('priority', 'id').all()
                )

                self.facilities = list(
                    PropertyLocationFacility.objects.filter(
                        property_location=self.property_location,
                        is_deleted=False,
                        facility__isnull=False,
                    )
                    .select_related('facility')
                    .order_by('priority', 'facility__priority', 'id')
                )
            else:
                self.property_location_pictures = []
                self.facilities = []

            combined = [
                {'item': item, 'is_location': False} for item in self.property_pictures
            ] + [
                {'item': item, 'is_location': True} for item in self.property_location_pictures
            ]

            def picture_sort_key(entry):
                item = entry['item']
                pt_id = item.picture_type_id
                is_top = 0 if pt_id in self.TOP_PICTURE_TYPE_IDS else 1
                top_order = self.TOP_PICTURE_TYPE_IDS.index(pt_id) if pt_id in self.TOP_PICTURE_TYPE_IDS else 999
                source_order = 1 if entry['is_location'] else 0
                return (is_top, top_order, source_order, item.priority, item.id)

            self.pictures = sorted(combined, key=picture_sort_key)

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['company'] = self.company
        context['property'] = self.property
        context['property_location'] = self.property_location
        context['property_pictures'] = self.property_pictures
        context['property_location_pictures'] = self.property_location_pictures
        context['pictures'] = self.pictures
        context['equipments'] = self.equipments
        context['facilities'] = self.facilities
        return context
