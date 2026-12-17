"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from unittest import TestCase
from django.db import transaction
from company.models import Staff
import warnings


class StaffModelTest(TestCase):
    """
    スタッフモデルのテスト
    """
    def setUp(self):
        warnings.simplefilter('ignore')
        self.staff = Staff.objects.get(pk=1)      # 売買 太郎

        if transaction.get_autocommit():
            transaction.set_autocommit(False)

    def tearDown(self):
        transaction.rollback()

    def test_full_name(self):
        self.assertEqual(self.staff.full_name, '売買 太郎')

    def test_staff_name(self):
        self.assertEqual(self.staff.staff_name, '売買 太郎 (部署:本店)')
