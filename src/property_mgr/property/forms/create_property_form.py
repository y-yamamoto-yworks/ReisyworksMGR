"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.utils.translation import gettext_lazy as _

from company.models import Department, Staff
from enums.models import PropertyType, PropertyStatus
from enums.models import BrokerageType
from enums.models import PropertyPublishType, HandoverType


class CreatePropertyForm(forms.Form):
    """
    物件新規作成フォーム
    """
    name = forms.CharField(
        label=_('物件取引名'),
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': '例: ○○町戸建、○○マンション201号室など'})
    )

    property_type = forms.ModelChoiceField(
        label=_('物件種別'),
        queryset=PropertyType.objects.filter(is_stopped=False).order_by('priority', 'id'),
        required=True,
        empty_label=None,
        initial=0,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_property_type'})
    )

    property_status = forms.ModelChoiceField(
        label=_('状況'),
        queryset=PropertyStatus.objects.filter(is_stopped=False).order_by('priority', 'id'),
        required=True,
        empty_label=None,
        initial=400,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_property_status'})
    )

    price = forms.IntegerField(
        label=_('価格'),
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'id': 'id_price', 'placeholder': '半角数字'})
    )

    price_comment = forms.CharField(
        label=_('価格コメント'),
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_price_comment'})
    )

    brokerage_type = forms.ModelChoiceField(
        label=_('媒介種別'),
        queryset=BrokerageType.objects.filter(is_stopped=False).order_by('priority', 'id'),
        required=False,
        empty_label=None,
        initial=0,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_brokerage_type'})
    )

    open_trader = forms.CharField(
        label=_('一般媒介業者'),
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'id': 'id_open_trader'})
    )

    department = forms.ModelChoiceField(
        label=_('担当部署'),
        queryset=Department.objects.filter(is_deleted=False, is_stopped=False).order_by('priority', 'id'),
        required=False,
        empty_label=None,
        initial=0,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_department'})
    )

    staff = forms.ModelChoiceField(
        label=_('担当者'),
        queryset=Staff.objects.filter(is_deleted=False, is_stopped=False).order_by('priority', 'id'),
        required=False,
        empty_label=None,
        initial=0,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_staff'})
    )

    property_publish_type = forms.ModelChoiceField(
        label=_('公開種別'),
        queryset=PropertyPublishType.objects.filter(is_stopped=False).order_by('priority', 'id'),
        required=False,
        empty_label=None,
        initial=0,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_property_publish_type'})
    )

    handover_type = forms.ModelChoiceField(
        label=_('引渡し'),
        queryset=HandoverType.objects.filter(is_stopped=False).order_by('priority', 'id'),
        required=False,
        empty_label=None,
        initial=0,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_handover_type'})
    )

    def clean_property_type(self):
        # 物件種別が不明ならエラー
        data = self.cleaned_data.get('property_type')
        if not data or data.id == 0:
            raise forms.ValidationError(_('物件種別を選択してください。'))
        return data

    def clean_property_status(self):
        # 状況が不明ならエラー
        data = self.cleaned_data.get('property_status')
        if not data or data.id == 0:
            raise forms.ValidationError(_('状況を選択してください。'))
        return data

    def clean_price(self):
        data = self.cleaned_data.get('price')
        if data is not None and data < 10000:
            raise forms.ValidationError(_('価格には10000円以上の金額を入力してください。'))
        return data
