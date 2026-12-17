"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

import os
import datetime
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class PropertyType(models.Model):
    """
    物件種別
    """
    id = models.IntegerField(_('id'), db_column='id', primary_key=True)
    name = models.CharField(_('name'), db_column='name', max_length=50)
    short_name = models.CharField(_('short_name'), db_column='short_name', max_length=50, null=True, blank=True)
    priority = models.IntegerField(_('priority'), db_column='priority', db_index=True, default=100)
    is_land = models.BooleanField(_('is_land'), db_column='is_land', db_index=True, default=False)
    is_house = models.BooleanField(_('is_house'), db_column='is_house', db_index=True, default=False)
    is_condo = models.BooleanField(_('is_condo'), db_column='is_condo', db_index=True, default=False)
    is_business = models.BooleanField(_('is_business'), db_column='is_business', db_index=True, default=False)
    is_new = models.BooleanField(_('is_new'), db_column='is_new', db_index=True, default=False)
    is_stopped = models.BooleanField(_('is_stopped'), db_column='is_stopped', db_index=True, default=False)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'property_type'
        ordering = ['priority', 'id']
        verbose_name = _('property_type')
        verbose_name_plural = _('property_types')

