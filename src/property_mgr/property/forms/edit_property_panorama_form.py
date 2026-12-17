"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django import forms
from django.utils.translation import gettext_lazy as _

from enums.models import PanoramaType
from property.models import PropertyPanorama


class EditPropertyPanoramaForm(forms.ModelForm):
    """
    物件パノラマ編集フォーム
    """
    class Meta:
        model = PropertyPanorama
        fields = [
            'panorama_type',
            'comment',
            'note',
            'priority',
            'is_publish_web',
        ]
        labels = {
            'panorama_type': _('パノラマ種別'),
            'priority': _('優先順'),
            'comment': _('コメント'),
            'note': _('備考'),
            'is_publish_web': _('WEB公開'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['panorama_type'].queryset = PanoramaType.objects.filter(
            is_stopped=False,
        ).order_by('priority', 'id').all()

        self.fields['note'].widget = forms.Textarea(attrs={'rows': 3})

        for key in self.fields.keys():
            field = self.fields[key]
            field.widget.attrs['ref'] = key
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
