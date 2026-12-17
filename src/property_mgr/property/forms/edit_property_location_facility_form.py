"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.utils.translation import gettext_lazy as _

from enums.models import Facility
from property.models import PropertyLocationFacility


class EditPropertyLocationFacilityForm(forms.ModelForm):
    """
    物件所在地周辺施設編集フォーム
    """
    class Meta:
        model = PropertyLocationFacility
        fields = [
            'facility',
            'facility_name',
            'distance',
            'priority',
        ]
        labels = {
            'facility': _('周辺施設'),
            'facility_name': _('施設名'),
            'distance': _('距離'),
            'priority': _('優先順'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['facility'].queryset = Facility.objects.filter(
            is_stopped=False,
        ).order_by('priority', 'id').all()

        for key in self.fields.keys():
            field = self.fields[key]
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
