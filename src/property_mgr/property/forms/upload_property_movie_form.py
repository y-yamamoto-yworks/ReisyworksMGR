"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _

from enums.models import MovieType


class UploadPropertyMovieForm(forms.Form):
    """
    物件動画アップロードフォーム
    """
    movie_type = forms.ModelChoiceField(
        label=_('動画種別'),
        queryset=MovieType.objects.filter(
            is_stopped=False,
        ).order_by('priority', 'id').all(),
        required=True,
    )

    movie = forms.FileField(
        label=_('動画ファイル'),
        required=True,
        widget=forms.FileInput(attrs={
            'accept': '.mp4,.mov'
        }),
        validators=[
            FileExtensionValidator(
                allowed_extensions=['mp4', 'mov'],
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
