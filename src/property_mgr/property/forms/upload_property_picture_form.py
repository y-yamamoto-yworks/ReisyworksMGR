"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _

from enums.models import PictureType


class UploadPropertyPictureForm(forms.Form):
    """
    物件画像アップロードフォーム
    """
    picture_type = forms.ModelChoiceField(
        label=_('画像種別'),
        queryset=PictureType.objects.filter(
            is_stopped=False,
        ).order_by('priority', 'id').all(),
        required=True,
    )

    image = forms.ImageField(
        label=_('画像ファイル'),
        required=True,
        widget=forms.FileInput(attrs={
            'accept': '.jpg,.jpeg,.png,.gif'
        }),
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'gif'],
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
