"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from enums.models import Pref
from masters.models import City


class SearchForPropertyStatusCheckForm(forms.Form):
    """
    物件確認検索フォーム
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 物件種別
        self.fields['is_land'] = forms.BooleanField(label=_('売土地'), required=False, initial=True)
        self.fields['is_house'] = forms.BooleanField(label=_('売家'), required=False, initial=True)
        self.fields['is_condo'] = forms.BooleanField(label=_('分譲マンション'), required=False, initial=True)
        self.fields['is_business'] = forms.BooleanField(label=_('事業用'), required=False, initial=True)

        # 都道府県・市区町村
        self.fields['pref'] = forms.ModelChoiceField(
            label=_('都道府県'),
            queryset=Pref.objects.filter(Q(is_trading_area=True) | Q(pk=0)).order_by('priority', 'id').all(),
            required=False,
            empty_label=None,
        )
        self.fields['pref'].widget.attrs['v-model'] = 'pref'
        self.fields['pref'].widget.attrs['v-on:change'] = 'changePref($event)'

        self.fields['city'] = forms.ModelChoiceField(
            label=_('市区町村'),
            queryset=City.objects.filter(Q(is_trading_area=True, is_stopped=False) | Q(pk=0)).order_by('priority', 'id').all(),
            required=False,
            empty_label=None,
        )
        self.fields['city'].widget.attrs['v-model'] = 'city'

        # 町名・建物名称
        self.fields['town_name'] = forms.CharField(
            label=_('町名'),
            required=False,
        )
        self.fields['building_name'] = forms.CharField(
            label=_('建物名称'),
            required=False,
        )

        for key, field in self.fields.items():
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, (forms.CheckboxSelectMultiple, forms.CheckboxInput)):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
