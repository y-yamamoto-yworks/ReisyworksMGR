"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from enums.models import Pref, PropertyLocationType
from masters.models import Area, City


class CreatePropertyLocationForm(forms.Form):
    """
    物件所在地作成フォーム
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['property_location_type'] = forms.ModelChoiceField(
            label=_('物件所在地種別'),
            queryset=PropertyLocationType.objects.filter(is_stopped=False).order_by('priority', 'id').all(),
            required=True,
        )
        self.fields['name'] = forms.CharField(
            label=_('物件所在地名称'),
            max_length=100,
            initial='',
            required=True,
        )

        self.fields['postal_code'] = forms.CharField(
            label=_('郵便番号'),
            max_length=10,
            initial='',
            required=False,
        )
        self.fields['postal_code'].widget.attrs['placeholder'] = '例: 999-9999'

        self.fields['pref'] = forms.ModelChoiceField(
            label=_('都道府県'),
            queryset=Pref.objects.filter(Q(is_trading_area=True) | Q(pk=0)).order_by('priority', 'id').all(),
            required=True,
        )
        self.fields['pref'].widget.attrs['v-model'] = 'pref'
        self.fields['pref'].widget.attrs['v-on:change'] = 'changePref($event)'

        self.fields['city'] = forms.ModelChoiceField(
            label=_('市区町村'),
            queryset=City.objects.filter(Q(is_trading_area=True, is_stopped=False) | Q(pk=0)).order_by('priority', 'id').all(),
            required=True,
        )
        self.fields['city'].widget.attrs['v-model'] = 'city'
        self.fields['city'].widget.attrs['v-on:change'] = 'changeCity($event)'

        self.fields['town_address'] = forms.CharField(
            label=_('町名'),
            max_length=255,
            initial='',
            required=True,
        )
        self.fields['house_no'] = forms.CharField(
            label=_('番地'),
            max_length=100,
            initial='',
            required=True,
        )

        self.fields['area'] = forms.ModelChoiceField(
            label=_('エリア'),
            queryset=Area.objects.filter(Q(is_stopped=False) | Q(pk=0)).order_by('kana', 'id').all(),
            required=True,
        )
        self.fields['area'].widget.attrs['v-model'] = 'area'

        self.fields['building_name'] = forms.CharField(
            label=_('建物名'),
            max_length=100,
            initial='',
            required=False,
        )

        self.fields['building_kana'] = forms.CharField(
            label=_('建物名カナ'),
            max_length=100,
            initial='',
            required=False,
        )

        self.fields['building_no'] = forms.CharField(
            label=_('棟名'),
            max_length=100,
            initial='',
            required=False,
        )

        for key in self.fields.keys():
            field = self.fields[key]
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
