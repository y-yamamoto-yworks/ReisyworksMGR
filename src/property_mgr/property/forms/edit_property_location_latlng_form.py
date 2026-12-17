"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.utils.translation import gettext_lazy as _

from property.models import PropertyLocation


class EditPropertyLocationLatLngForm(forms.ModelForm):
    """
    物件所在地 緯度経度フォーム
    """
    class Meta:
        model = PropertyLocation
        fields = [
            'lat',
            'lng',
        ]
        labels = {
            'lat': _('緯度'),
            'lng': _('経度'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for key in self.fields.keys():
            field = self.fields[key]
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
