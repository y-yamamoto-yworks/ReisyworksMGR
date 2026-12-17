"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.utils.translation import gettext_lazy as _


class DeletePropertyLocationFacilityForm(forms.Form):
    """
    物件所在地周辺施設削除フォーム
    """
    confirm = forms.BooleanField(
        label=_('削除確認'),
        required=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'ref': 'confirm',
        }),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key in self.fields.keys():
            field = self.fields[key]
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'
