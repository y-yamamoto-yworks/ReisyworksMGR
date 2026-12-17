"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from company.models import Company
from masters.models import City


class SearchMapIndexView(TemplateView):
    """地図検索インデックス"""
    template_name = 'search_map/index.html'

    def __init__(self, **kwargs):
        self.user = None
        self.company = None
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.company = Company.objects.get(pk=settings.COMPANY_ID)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['company'] = self.company
        context['cities'] = City.objects.filter(
            is_trading_area=True,
            is_stopped=False,
            lat__gt=0,
            lng__gt=0,
        ).order_by('pref__priority', 'pref__id', 'priority', 'id').all()
        return context
