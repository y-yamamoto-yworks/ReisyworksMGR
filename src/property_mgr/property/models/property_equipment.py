"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from lib.convert import *
from lib.functions import *
from .property import Property
from users.models import User
from enums.models import Equipment


class PropertyEquipment(models.Model):
    """
    物件設備
    """
    id = models.AutoField(_('id'), db_column='id', primary_key=True)

    property_item = models.ForeignKey(
        Property,
        db_column='property_id',
        related_name='property_equipments',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )

    equipment = models.ForeignKey(
        Equipment,
        db_column='equipment_id',
        related_name='property_equipments',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    note = models.CharField(_('note'), db_column='note', max_length=255, null=True, blank=True)
    priority = models.IntegerField(_('priority'), db_column='priority', db_index=True, default=100)

    created_at = models.DateTimeField(_('created_at'), db_column='created_at', default=timezone.now)
    created_user = models.ForeignKey(
        User,
        db_column='created_user_id',
        related_name='created_property_equipments',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    updated_at = models.DateTimeField(_('updated_at'), db_column='updated_at', default=timezone.now)
    updated_user = models.ForeignKey(
        User,
        db_column='updated_user_id',
        related_name='updated_property_equipments',
        db_index=True,
        on_delete=models.PROTECT,
        default=0,
    )
    is_deleted = models.BooleanField(_('is_deleted'), db_column='is_deleted', db_index=True, default=False)

    class Meta:
        managed = False
        db_table = 'property_equipment'
        ordering = ['property_item_id', 'priority', 'id']
        verbose_name = _('property_equipment')
        verbose_name_plural = _('property_equipments')

    def __str__(self):
        return self.equipment.name if self.equipment_id else ""

    @property
    def idb64(self):
        return base64_decode_id(self.pk)
