"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.urls import reverse_lazy
from django.views.generic import FormView
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required

from api.api_helper import ApiHelper
from lib.convert import *
from property.models import Property
from search.forms import SearchForPropertyStatusCheckForm


class SearchForPropertyStatusCheckView(FormView):
    """
    物件確認検索
    """
    form_class = SearchForPropertyStatusCheckForm
    template_name = 'search/search_for_property_status_check.html'

    def __init__(self, **kwargs):
        self.user = None
        self.is_searched = False
        self.form_data = {}
        self.page_number = 1
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        page_number = kwargs.get('page_number')
        if page_number:
            self.page_number = xint(page_number)

        if request.method == 'GET' and request.GET:
            self.is_searched = True
            self.form_data = request.GET

        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.request.method == 'GET' and self.is_searched:
            kwargs['data'] = self.form_data
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        default_pref = str(getattr(settings, 'DEFAULT_PREF_ID', 0) or 0)
        initial['pref'] = default_pref
        initial['city'] = '0'
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['api_key'] = ApiHelper.get_key()
        context['is_searched'] = self.is_searched

        default_pref_id = str(getattr(settings, 'DEFAULT_PREF_ID', 0) or 0)
        context['default_pref_id'] = default_pref_id

        if self.is_searched:
            conditions = Q(is_deleted=False, property_location__is_deleted=False)
            data = self.form_data

            # 物件種別
            type_q = Q()
            if data.get('is_land'):
                type_q |= Q(property_type__is_land=True)
            if data.get('is_house'):
                type_q |= Q(property_type__is_house=True)
            if data.get('is_condo'):
                type_q |= Q(property_type__is_condo=True)
            if data.get('is_business'):
                type_q |= Q(property_type__is_business=True)
            if type_q:
                conditions.add(type_q, Q.AND)
            else:
                conditions.add(Q(pk__in=[]), Q.AND)

            # 都道府県・市区町村
            city_id = data.get('city')
            pref_id = data.get('pref')
            if city_id and city_id != '0':
                conditions.add(Q(property_location__city_id=city_id), Q.AND)
            elif pref_id and pref_id != '0':
                conditions.add(Q(property_location__pref_id=pref_id), Q.AND)

            # 町名（都道府県・市区町村が未選択でも適用）
            town_name = (data.get('town_name') or '').strip()
            if town_name:
                conditions.add(
                    Q(property_location__town_address__contains=town_name)
                    | Q(property_location__town_name__contains=town_name),
                    Q.AND,
                )

            # 建物名称（部分一致）
            building_name = (data.get('building_name') or '').strip()
            if building_name:
                conditions.add(Q(property_location__building_name__contains=building_name), Q.AND)

            properties = Property.objects.select_related(
                'property_location',
                'property_location__pref',
                'property_location__city',
                'property_type',
                'property_status',
            ).filter(conditions).order_by(
                'property_location__city__priority',
                'property_type__priority',
                '-property_status__is_active',
                '-id',
            ).all()

            if properties:
                paginator = Paginator(properties, settings.PROPERTY_LIST_PAGE_SIZE)
                page = paginator.get_page(self.page_number)
                context['properties'] = page
                context['page_base_url'] = reverse_lazy('search_for_property_status_check')

            query_params = self.form_data.copy()
            query_params.pop('csrfmiddlewaretoken', None)
            context['query_string'] = query_params.urlencode()

        return context

    def form_valid(self, form):
        if self.request.method in ('POST', 'PUT'):
            self.is_searched = True
            self.form_data = form.data
            self.page_number = 1
        return self.render_to_response(self.get_context_data(form=form))
