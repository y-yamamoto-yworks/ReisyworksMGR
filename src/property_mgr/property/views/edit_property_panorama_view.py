"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.encoding import escape_uri_path
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import UpdateView

from property.models import Property, PropertyPanorama
from property.forms import EditPropertyPanoramaForm


class EditPropertyPanoramaView(UpdateView):
    """
    物件パノラマ編集ビュー
    """
    model = PropertyPanorama
    form_class = EditPropertyPanoramaForm
    template_name = 'property/edit_property_panorama.html'
    success_url = reverse_lazy('property_index')

    def __init__(self, **kwargs):
        self.user = None
        self.back_url = None
        self.property = None
        self.property_panorama = None
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.back_url = request.GET.get('back_url')

        property_oid = kwargs.get('property_oid')
        self.property = get_object_or_404(
            Property.objects.select_related('property_location'),
            oid=property_oid,
            is_deleted=False
        )

        panorama_id = kwargs.get('id')
        self.property_panorama = get_object_or_404(
            PropertyPanorama,
            pk=panorama_id,
            property_item=self.property,
            is_deleted=False
        )

        self.kwargs['pk'] = self.property_panorama.pk

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['data'] = self.property_panorama
        context['property'] = self.property
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため保存できません。')
            return redirect(self.get_success_url())
        else:
            form.save(commit=False)
            form.instance.updated_at = timezone.now()
            form.instance.updated_user = self.user
            form.instance.save()
            messages.success(self.request, 'パノラマ情報を保存しました。')
            return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '保存に失敗しました。')
        return super().form_invalid(form)

    def get_success_url(self):
        if self.back_url and url_has_allowed_host_and_scheme(
            url=self.back_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure(),
        ):
            return self.back_url
        return reverse_lazy(
            'property_property',
            kwargs={'oid': self.property.oid}
        ) + '?page=panoramas_page#panorama-anchor'
