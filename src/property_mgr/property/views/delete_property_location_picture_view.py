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
from django.views.generic import FormView

from property.models import PropertyLocation, PropertyLocationPicture
from property.forms import DeletePropertyLocationPictureForm


class DeletePropertyLocationPictureView(FormView):
    """
    物件所在地画像削除ビュー
    """
    form_class = DeletePropertyLocationPictureForm
    template_name = 'property/delete_property_location_picture.html'
    success_url = reverse_lazy('property_index')

    def __init__(self, **kwargs):
        self.user = None
        self.back_url = None
        self.property_location = None
        self.property_location_picture = None
        super().__init__(**kwargs)

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        self.user = self.request.user
        if not self.user:
            raise Http404

        self.back_url = request.GET.get('back_url')

        oid = kwargs.get('property_location_oid')
        self.property_location = get_object_or_404(
            PropertyLocation,
            oid=oid,
            is_deleted=False
        )

        picture_id = kwargs.get('id')
        self.property_location_picture = get_object_or_404(
            PropertyLocationPicture,
            pk=picture_id,
            property_location=self.property_location,
            is_deleted=False
        )

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['data'] = self.property_location_picture
        context['property_location'] = self.property_location
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため削除できません。')
            return redirect(self.get_success_url())

        if self.property_location_picture:
            self.property_location_picture.is_deleted = True
            self.property_location_picture.updated_at = timezone.now()
            self.property_location_picture.updated_user = self.user
            self.property_location_picture.save()
            messages.success(self.request, '所在地画像を削除しました。')

        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '削除確認にチェックを入れてください。')
        return super().form_invalid(form)

    def get_success_url(self):
        if self.back_url and url_has_allowed_host_and_scheme(
            url=self.back_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure(),
        ):
            return self.back_url

        return reverse_lazy('property_property_location', kwargs={'oid': self.property_location.oid}) + '?page=pictures_page'
