"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _

from enums.models import PanoramaType


class UploadPropertyPanoramaForm(forms.Form):
    """
    物件パノラマアップロードフォーム
    """
    panorama_type = forms.ModelChoiceField(
        label=_('パノラマ種別'),
        queryset=PanoramaType.objects.filter(
            is_stopped=False,
        ).order_by('priority', 'id').all(),
        required=True,
    )

    panorama = forms.ImageField(
        label=_('パノラマファイル'),
        required=True,
        widget=forms.FileInput(attrs={
            'accept': '.jpg,.jpeg,.png'
        }),
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png'],
            )
        ],
    )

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
