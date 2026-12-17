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


class BrokerageType(models.Model):
    """
    媒介種別
    """
    id = models.IntegerField(_('id'), db_column='id', primary_key=True)
    name = models.CharField(_('name'), db_column='name', max_length=50)
    short_name = models.CharField(_('short_name'), db_column='short_name', max_length=50, null=True, blank=True)
    priority = models.IntegerField(_('priority'), db_column='priority', db_index=True, default=100)
    is_own = models.BooleanField(_('is_own'), db_column='is_own', db_index=True, default=False)
    is_direct = models.BooleanField(_('is_direct'), db_column='is_direct', db_index=True, default=False)
    is_seller = models.BooleanField(_('is_seller'), db_column='is_seller', db_index=True, default=False)
    is_agent = models.BooleanField(_('is_agent'), db_column='is_agent', db_index=True, default=False)
    is_stopped = models.BooleanField(_('is_stopped'), db_column='is_stopped', db_index=True, default=False)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'brokerage_type'
        ordering = ['priority', 'id']
        verbose_name = _('brokerage_type')
        verbose_name_plural = _('brokerage_types')

