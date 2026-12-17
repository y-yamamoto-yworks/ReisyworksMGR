"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from rest_framework import pagination
from rest_framework.response import Response


class ListApiPagination(pagination.LimitOffsetPagination):
    """リスト用ページネーション"""
    default_limit = 20

    def get_paginated_response(self, data):
        return Response({
            'count': self.count,
            'limit': self.limit,
            'offset': self.offset,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'list': data,
        })
