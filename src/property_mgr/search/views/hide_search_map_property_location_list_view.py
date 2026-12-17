"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.conf import settings
from django.db.models import Q
from django.http import Http404
from django.views.generic import FormView
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.urls import reverse_lazy
from lib.convert import *
from api.api_helper import ApiHelper
from property.models import PropertyLocation
from search.forms import SearchPropertyLocationNameAreaForm


class HideSearchMapPropertyLocationListView(FormView):
    """
    地図非表示物件所在地一覧
    """
    form_class = SearchPropertyLocationNameAreaForm
    template_name = 'search/hide_search_map_property_location_list.html'

    def __init__(self, **kwargs):
        self.user = None
        self.name = None
        self.pref = None
        self.city = None
        self.area = None
        self.page_number = 1

        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        if request.method == 'GET':
            self.name = request.GET.get('name', None)
            self.pref = request.GET.get('pref', None)
            self.city = request.GET.get('city', None)
            self.area = request.GET.get('area', None)

        page_number = kwargs.get('page_number')
        if page_number:
            self.page_number = xint(page_number)

        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()
        initial['name'] = self.name
        if self.pref is not None:
            initial['pref'] = self.pref
        elif getattr(settings, 'DEFAULT_PREF_ID', None):
            initial['pref'] = str(settings.DEFAULT_PREF_ID)
        else:
            initial['pref'] = '0'
        initial['city'] = self.city if self.city is not None else '0'
        initial['area'] = self.area if self.area is not None else '0'
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['api_key'] = ApiHelper.get_key()

        conditions = Q(hide_search_map=True, is_deleted=False)
        if self.name:
            conditions.add(
                Q(name__contains=self.name) | Q(building_name__contains=self.name),
                Q.AND
            )

        if self.area and self.area != '0':
            conditions.add(Q(area_id=self.area), Q.AND)
        elif self.city and self.city != '0':
            conditions.add(Q(city_id=self.city), Q.AND)

        property_locations = PropertyLocation.objects.filter(conditions).order_by(
            'city__priority',
            'property_location_type__priority',
            'name',
            '-id',
        ).all()

        if property_locations:
            paginator = Paginator(property_locations, settings.PROPERTY_LIST_PAGE_SIZE)
            page = paginator.get_page(self.page_number)
            context['property_locations'] = page
            context['page_base_url'] = reverse_lazy('search_property_locations_hide_search_map')

        default_pref_id = str(getattr(settings, 'DEFAULT_PREF_ID', 0) or 0)
        context['default_pref_id'] = default_pref_id
        context['default_name'] = self.name or ''
        context['default_pref'] = self.pref if self.pref is not None else default_pref_id
        context['default_city'] = self.city if self.city is not None else '0'
        context['default_area'] = self.area if self.area is not None else '0'

        return context

    def form_valid(self, form):
        if self.request.method in ('POST', 'PUT'):
            self.name = form.data.get('name') or None
            self.pref = form.data.get('pref') or None
            self.city = form.data.get('city') or None
            self.area = form.data.get('area') or None
            self.page_number = 1

        return self.render_to_response(self.get_context_data())
