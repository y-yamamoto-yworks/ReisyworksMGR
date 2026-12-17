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
from enums.models import BrokerageType, PropertyPublishType, PropertyStatus
from lib.convert import *
from property.models import Property
from search.forms import SearchPropertyForm


class SearchPropertyListView(FormView):
    """
    物件条件検索
    """
    form_class = SearchPropertyForm
    template_name = 'search/search_property_list.html'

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
        initial['area'] = '0'
        initial['railway'] = '0'
        initial['station'] = '0'
        initial['department'] = '0'
        initial['staff'] = '0'
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        context['api_key'] = ApiHelper.get_key()
        context['is_searched'] = self.is_searched

        default_pref_id = str(getattr(settings, 'DEFAULT_PREF_ID', 0) or 0)
        context['default_pref_id'] = default_pref_id
        context['default_active_status_ids'] = [
            str(s.id)
            for s in PropertyStatus.objects.filter(is_stopped=False, is_active=True).order_by('priority', 'id')
        ]
        context['default_brokerage_type_ids'] = [
            str(b.id)
            for b in BrokerageType.objects.filter(is_stopped=False).order_by('priority', 'id')
        ]
        context['default_property_publish_type_ids'] = [
            str(p.id)
            for p in PropertyPublishType.objects.filter(is_stopped=False).order_by('priority', 'id')
        ]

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

            # 物件状況
            statuses = data.getlist('property_statuses') if hasattr(data, 'getlist') else data.get('property_statuses', [])
            if statuses:
                conditions.add(Q(property_status_id__in=statuses), Q.AND)
            else:
                conditions.add(Q(pk__in=[]), Q.AND)

            # 物件名（物件取引名 / 物件所在地名 / 建物名称）
            name = (data.get('name') or '').strip()
            if name:
                conditions.add(
                    Q(name__contains=name)
                    | Q(property_location__name__contains=name)
                    | Q(property_location__building_name__contains=name),
                    Q.AND,
                )

            # 市区町村・エリア
            area_id = data.get('area')
            city_id = data.get('city')
            pref_id = data.get('pref')
            if area_id and area_id != '0':
                conditions.add(Q(property_location__area_id=area_id), Q.AND)
            elif city_id and city_id != '0':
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


            # 最寄り駅・徒歩時間（徒歩時間は駅指定時かつ到達手段が徒歩のみ有効）
            station_id = data.get('station')
            station_time = xint(data.get('station_time'))
            if station_id and station_id != '0':
                if station_time > 0:
                    conditions.add(
                        Q(
                            property_location__station1_id=station_id,
                            property_location__arrival_type1_id=1,
                            property_location__station_time1__lte=station_time,
                        )
                        | Q(
                            property_location__station2_id=station_id,
                            property_location__arrival_type2_id=1,
                            property_location__station_time2__lte=station_time,
                        )
                        | Q(
                            property_location__station3_id=station_id,
                            property_location__arrival_type3_id=1,
                            property_location__station_time3__lte=station_time,
                        ),
                        Q.AND,
                    )
                else:
                    conditions.add(
                        Q(property_location__station1_id=station_id)
                        | Q(property_location__station2_id=station_id)
                        | Q(property_location__station3_id=station_id),
                        Q.AND,
                    )

            # 築年
            lower_build_year = xint(data.get('lower_build_year'))
            upper_build_year = xint(data.get('upper_build_year'))
            if lower_build_year >= 1:
                conditions.add(Q(build_year__gte=lower_build_year), Q.AND)
            if upper_build_year >= 1:
                conditions.add(Q(build_year__lte=upper_build_year), Q.AND)

            # 媒介種別
            brokerage_types = data.getlist('brokerage_types') if hasattr(data, 'getlist') else data.get('brokerage_types', [])
            if brokerage_types:
                conditions.add(Q(brokerage_type_id__in=brokerage_types), Q.AND)
            else:
                conditions.add(Q(pk__in=[]), Q.AND)

            # 物件公開種別
            publish_types = data.getlist('property_publish_types') if hasattr(data, 'getlist') else data.get('property_publish_types', [])
            if publish_types:
                conditions.add(Q(property_publish_type_id__in=publish_types), Q.AND)
            else:
                conditions.add(Q(pk__in=[]), Q.AND)

            # オーナーチェンジ
            if data.get('is_owner_change'):
                conditions.add(Q(is_owner_change=True), Q.AND)

            # 売主名・登記名義人名・不動産番号
            seller_name = (data.get('seller_name') or '').strip()
            if seller_name:
                conditions.add(Q(seller_name__contains=seller_name), Q.AND)

            registered_holder_name = (data.get('registered_holder_name') or '').strip()
            if registered_holder_name:
                conditions.add(Q(registered_holder_name__contains=registered_holder_name), Q.AND)

            property_no = (data.get('property_no') or '').strip()
            if property_no:
                conditions.add(Q(property_no__contains=property_no), Q.AND)

            # 価格（万円入力）
            lower_price = xint(data.get('lower_price'))
            upper_price = xint(data.get('upper_price'))
            if lower_price >= 1:
                conditions.add(Q(price__gte=lower_price * 10000), Q.AND)
            if upper_price >= 1:
                conditions.add(Q(price__lte=upper_price * 10000), Q.AND)

            # 土地面積
            lower_land_area = xfloat(data.get('lower_land_area'))
            upper_land_area = xfloat(data.get('upper_land_area'))
            if lower_land_area >= 1:
                conditions.add(Q(land_area__gte=lower_land_area), Q.AND)
            if upper_land_area >= 1:
                conditions.add(Q(land_area__lte=upper_land_area), Q.AND)

            # 居住面積（延床面積条件 / 専有面積条件）
            lower_living_area = xfloat(data.get('lower_living_area'))
            upper_living_area = xfloat(data.get('upper_living_area'))
            if lower_living_area >= 1 or upper_living_area >= 1:
                floor_q = Q(total_floor_area__gt=0)
                room_q = Q(room_area__gt=0)
                if lower_living_area >= 1:
                    floor_q &= Q(total_floor_area__gte=lower_living_area)
                    room_q &= Q(room_area__gte=lower_living_area)
                if upper_living_area >= 1:
                    floor_q &= Q(total_floor_area__lte=upper_living_area)
                    room_q &= Q(room_area__lte=upper_living_area)
                conditions.add(floor_q | room_q, Q.AND)

            # 居室数
            lower_room_count = xint(data.get('lower_room_count'))
            upper_room_count = xint(data.get('upper_room_count'))
            if lower_room_count >= 1:
                conditions.add(Q(layout_type__room_count__gte=lower_room_count), Q.AND)
            if upper_room_count >= 1:
                conditions.add(Q(layout_type__room_count__lte=upper_room_count), Q.AND)

            # 駐車場有（売家駐車場有 / 分譲マンション駐車場有）
            if data.get('has_parking'):
                conditions.add(
                    Q(house_parking=True) | Q(condo_parking__is_attached=True),
                    Q.AND,
                )

            # 担当部署・担当者
            department_id = data.get('department')
            if department_id and department_id != '0':
                conditions.add(Q(department_id=department_id), Q.AND)

            staff_id = data.get('staff')
            if staff_id and staff_id != '0':
                conditions.add(Q(staff_id=staff_id), Q.AND)

            properties = Property.objects.select_related(
                'property_location',
                'property_location__pref',
                'property_location__city',
                'property_location__station1',
                'property_location__station1__railway',
                'property_location__arrival_type1',
                'property_location__station2',
                'property_location__station2__railway',
                'property_location__arrival_type2',
                'property_location__station3',
                'property_location__station3__railway',
                'property_location__arrival_type3',
                'property_type',
                'brokerage_type',
                'property_status',
                'property_publish_type',
                'structure',
                'layout_type',
                'kitchen_type1',
                'kitchen_type2',
                'kitchen_type3',
                'condo_parking',
                'department',
                'staff',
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
                context['page_base_url'] = reverse_lazy('search_properties')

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
