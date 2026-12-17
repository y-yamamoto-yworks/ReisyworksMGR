"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from company.models import Department, Staff
from enums.models import BrokerageType, Pref, PropertyPublishType, PropertyStatus
from masters.models import Area, City, Railway, Station


class SearchPropertyForm(forms.Form):
    """
    物件条件検索フォーム
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 物件種別
        self.fields['is_land'] = forms.BooleanField(label=_('売土地'), required=False, initial=True)
        self.fields['is_house'] = forms.BooleanField(label=_('売家'), required=False, initial=True)
        self.fields['is_condo'] = forms.BooleanField(label=_('分譲マンション'), required=False, initial=True)
        self.fields['is_business'] = forms.BooleanField(label=_('事業用'), required=False, initial=True)

        # 物件状況
        status_choices = [
            (str(s.id), s.name)
            for s in PropertyStatus.objects.filter(is_stopped=False).order_by('priority', 'id')
        ]
        active_status_ids = [
            str(s.id)
            for s in PropertyStatus.objects.filter(is_stopped=False, is_active=True).order_by('priority', 'id')
        ]
        self.fields['property_statuses'] = forms.MultipleChoiceField(
            label=_('物件状況'),
            choices=status_choices,
            widget=forms.CheckboxSelectMultiple,
            required=False,
            initial=active_status_ids,
        )

        # 物件名
        self.fields['name'] = forms.CharField(
            label=_('物件名'),
            required=False,
        )

        # 市区町村・エリア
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
        self.fields['city'].widget.attrs['v-on:change'] = 'changeCity($event)'

        self.fields['town_name'] = forms.CharField(
            label=_('町名'),
            required=False,
        )

        self.fields['area'] = forms.ModelChoiceField(
            label=_('エリア'),
            queryset=Area.objects.filter(Q(is_stopped=False) | Q(pk=0)).order_by('kana', 'id').all(),
            required=False,
            empty_label=None,
        )
        self.fields['area'].widget.attrs['v-model'] = 'area'

        # 最寄り駅
        self.fields['railway'] = forms.ModelChoiceField(
            label=_('沿線'),
            queryset=Railway.objects.filter(Q(is_stopped=False, is_trading=True) | Q(pk=0)).order_by('priority', 'id').all(),
            required=False,
            empty_label=None,
        )
        self.fields['railway'].widget.attrs['v-model'] = 'railway'
        self.fields['railway'].widget.attrs['v-on:change'] = 'changeRailway($event)'

        self.fields['station'] = forms.ModelChoiceField(
            label=_('駅'),
            queryset=Station.objects.filter(Q(is_stopped=False, is_trading=True) | Q(pk=0)).order_by('priority', 'id').all(),
            required=False,
            empty_label=None,
        )
        self.fields['station'].widget.attrs['v-model'] = 'station'

        self.fields['station_time'] = forms.IntegerField(
            label=_('徒歩時間'),
            required=False,
        )

        # 築年（西暦）
        self.fields['lower_build_year'] = forms.IntegerField(label=_('築年下限'), required=False)
        self.fields['upper_build_year'] = forms.IntegerField(label=_('築年上限'), required=False)

        # 媒介種別
        brokerage_choices = [
            (str(b.id), b.name)
            for b in BrokerageType.objects.filter(is_stopped=False).order_by('priority', 'id')
        ]
        self.fields['brokerage_types'] = forms.MultipleChoiceField(
            label=_('媒介種別'),
            choices=brokerage_choices,
            widget=forms.CheckboxSelectMultiple,
            required=False,
            initial=[c[0] for c in brokerage_choices],
        )

        # 物件公開種別
        publish_type_choices = [
            (str(p.id), p.name)
            for p in PropertyPublishType.objects.filter(is_stopped=False).order_by('priority', 'id')
        ]
        self.fields['property_publish_types'] = forms.MultipleChoiceField(
            label=_('物件公開種別'),
            choices=publish_type_choices,
            widget=forms.CheckboxSelectMultiple,
            required=False,
            initial=[c[0] for c in publish_type_choices],
        )

        # オーナーチェンジ
        self.fields['is_owner_change'] = forms.BooleanField(
            label=_('オーナーチェンジ'),
            required=False,
        )

        # 売主・登記情報
        self.fields['seller_name'] = forms.CharField(label=_('売主名'), required=False)
        self.fields['registered_holder_name'] = forms.CharField(label=_('登記名義人名'), required=False)
        self.fields['property_no'] = forms.CharField(label=_('不動産番号'), required=False)

        # 価格・面積・居室数
        self.fields['lower_price'] = forms.IntegerField(label=_('価格下限'), required=False)
        self.fields['upper_price'] = forms.IntegerField(label=_('価格上限'), required=False)
        self.fields['lower_land_area'] = forms.DecimalField(label=_('土地面積下限'), required=False)
        self.fields['upper_land_area'] = forms.DecimalField(label=_('土地面積上限'), required=False)
        self.fields['lower_living_area'] = forms.DecimalField(label=_('居住面積下限'), required=False)
        self.fields['upper_living_area'] = forms.DecimalField(label=_('居住面積上限'), required=False)
        self.fields['lower_room_count'] = forms.IntegerField(label=_('居室数下限'), required=False)
        self.fields['upper_room_count'] = forms.IntegerField(label=_('居室数上限'), required=False)

        # 駐車場有
        self.fields['has_parking'] = forms.BooleanField(label=_('駐車場有'), required=False)

        # 担当部署・担当者
        self.fields['department'] = forms.ModelChoiceField(
            label=_('担当部署'),
            queryset=Department.objects.filter(Q(is_stopped=False, is_deleted=False) | Q(pk=0)).order_by('priority', 'id').all(),
            required=False,
            empty_label=None,
        )
        self.fields['staff'] = forms.ModelChoiceField(
            label=_('担当者'),
            queryset=Staff.objects.filter(Q(is_stopped=False, is_deleted=False) | Q(pk=0)).order_by('priority', 'id').all(),
            required=False,
            empty_label=None,
        )

        for key, field in self.fields.items():
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, (forms.CheckboxSelectMultiple, forms.CheckboxInput)):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
