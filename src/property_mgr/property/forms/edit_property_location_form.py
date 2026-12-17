"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from masters.models import Railway
from property.models import PropertyLocation


class EditPropertyLocationForm(forms.ModelForm):
    """
    物件所在地編集フォーム
    """
    class Meta:
        model = PropertyLocation
        fields = [
            'name',
            'property_location_type',
            'hide_search_map',
            'postal_code',
            'pref',
            'city',
            'town_address',
            'town_name',
            'house_no',
            'building_name',
            'building_kana',
            'building_no',
            'area',
            'elementary_school',
            'elementary_school_distance',
            'junior_high_school',
            'junior_high_school_distance',
            'around_comment',
            'arrival_type1',
            'station1',
            'station_time1',
            'bus_stop1',
            'bus_stop_time1',
            'arrival_type2',
            'station2',
            'station_time2',
            'bus_stop2',
            'bus_stop_time2',
            'arrival_type3',
            'station3',
            'station_time3',
            'bus_stop3',
            'bus_stop_time3',
            'other_transportation',
            'road_frontage_type',
            'road_direction1',
            'road_type1',
            'road_width1',
            'road_frontage1',
            'road_direction2',
            'road_type2',
            'road_width2',
            'road_frontage2',
            'road_direction3',
            'road_type3',
            'road_width3',
            'road_frontage3',
            'road_direction4',
            'road_type4',
            'road_width4',
            'road_frontage4',
            'city_planning',
            'zoning',
            'zoning_comment',
            'special_use_district',
            'other_regulation',
            'building_coverage_ratio',
            'building_coverage_ratio_comment',
            'floor_area_ratio',
            'floor_area_ratio_comment',
            'terrain',
            'property_location_note',
        ]
        labels = {
            'name': _('所在地名'),
            'property_location_type': _('種別'),
            'hide_search_map': _('地図検索非表示'),
            'postal_code': _('郵便番号'),
            'pref': _('都道府県'),
            'city': _('市区町村'),
            'town_address': _('住所町域'),
            'town_name': _('ポータル町名'),
            'house_no': _('番地'),
            'building_name': _('建物名'),
            'building_kana': _('建物名カナ'),
            'building_no': _('棟番号'),
            'area': _('エリア'),
            'elementary_school': _('小学校区'),
            'elementary_school_distance': _('小学校距離'),
            'junior_high_school': _('中学校区'),
            'junior_high_school_distance': _('中学校距離'),
            'around_comment': _('周辺環境コメント'),
            'arrival_type1': _('駅到着種別1'),
            'station1': _('駅1'),
            'station_time1': _('駅到着時間1'),
            'bus_stop1': _('バス停1'),
            'bus_stop_time1': _('バス停到着時間1'),
            'arrival_type2': _('駅到着種別2'),
            'station2': _('駅2'),
            'station_time2': _('駅到着時間2'),
            'bus_stop2': _('バス停2'),
            'bus_stop_time2': _('バス停到着時間2'),
            'arrival_type3': _('駅到着種別3'),
            'station3': _('駅3'),
            'station_time3': _('駅到着時間3'),
            'bus_stop3': _('バス停3'),
            'bus_stop_time3': _('バス停到着時間3'),
            'other_transportation': _('その他交通'),
            'road_frontage_type': _('接道種別'),
            'road_direction1': _('接道方角1'),
            'road_type1': _('道路種別1'),
            'road_width1': _('幅員1'),
            'road_frontage1': _('接面1'),
            'road_direction2': _('接道方角2'),
            'road_type2': _('道路種別2'),
            'road_width2': _('幅員2'),
            'road_frontage2': _('接面2'),
            'road_direction3': _('接道方角3'),
            'road_type3': _('道路種別3'),
            'road_width3': _('幅員3'),
            'road_frontage3': _('接面3'),
            'road_direction4': _('接道方角4'),
            'road_type4': _('道路種別4'),
            'road_width4': _('幅員4'),
            'road_frontage4': _('接面4'),
            'city_planning': _('都市計画'),
            'zoning': _('用途地域'),
            'zoning_comment': _('用途地域コメント'),
            'special_use_district': _('特別用途地区'),
            'other_regulation': _('その他規制'),
            'building_coverage_ratio': _('建蔽率'),
            'building_coverage_ratio_comment': _('建蔽率コメント'),
            'floor_area_ratio': _('容積率'),
            'floor_area_ratio_comment': _('容積率コメント'),
            'terrain': _('地勢'),
            'property_location_note': _('所在地備考'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['postal_code'].widget.attrs['placeholder'] = '例: 999-9999'

        self.fields['pref'].widget.attrs['v-model'] = 'pref'
        self.fields['pref'].widget.attrs['v-on:change'] = 'changePref($event)'
        self.fields['city'].widget.attrs['v-model'] = 'city'
        self.fields['city'].widget.attrs['v-on:change'] = 'changeCity($event)'
        self.fields['town_address'].widget.attrs['v-model'] = 'townAddress'
        self.fields['town_name'].widget.attrs['v-model'] = 'townName'
        self.fields['area'].widget.attrs['v-model'] = 'area'
        self.fields['elementary_school'].widget.attrs['v-model'] = 'elementarySchool'
        self.fields['junior_high_school'].widget.attrs['v-model'] = 'juniorHighSchool'

        self.fields['property_location_note'].widget = forms.Textarea()

        for i in range(1, 4):
            station = getattr(self.instance, f'station{i}', None)
            initial_railway = station.railway_id if station and hasattr(station, 'railway_id') else 0

            self.fields[f'railway{i}'] = forms.ModelChoiceField(
                label=_('沿線' + str(i)),
                queryset=Railway.objects.filter(
                    Q(is_trading=True, is_stopped=False) | Q(pk=0)
                ).order_by('priority', 'id').all(),
                required=False,
                empty_label=None,
                initial=initial_railway,
            )
            self.fields[f'railway{i}'].widget.attrs['v-model'] = f'railway{i}'
            self.fields[f'railway{i}'].widget.attrs['v-on:change'] = f'changeRailway{i}($event)'
            self.fields[f'station{i}'].widget.attrs['v-model'] = f'station{i}'

        for key in self.fields.keys():
            field = self.fields[key]
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
