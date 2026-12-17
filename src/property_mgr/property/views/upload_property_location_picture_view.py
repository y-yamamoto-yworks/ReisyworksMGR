"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

import os
from PIL import Image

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

from enums.models import PictureType
from lib.image_helper import ImageHelper
from lib.media_helper import MediaHelper
from property.models import PropertyLocation, PropertyLocationPicture
from property.forms import UploadPropertyLocationPictureForm


class UploadPropertyLocationPictureView(FormView):
    """
    物件所在地画像アップロードビュー
    """
    form_class = UploadPropertyLocationPictureForm
    template_name = 'property/upload_property_location_picture.html'
    success_url = reverse_lazy('property_index')

    def __init__(self, **kwargs):
        self.user = None
        self.property_location = None
        self.property_location_picture = None
        self.back_url = None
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

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        if self.back_url and url_has_allowed_host_and_scheme(
            url=self.back_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure(),
        ):
            return self.back_url
        return reverse_lazy('property_property_location', kwargs={'oid': self.property_location.oid}) + '?page=pictures_page'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property_location'] = self.property_location
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため追加できません。')
            return redirect(self.get_success_url())

        if self.request.method == 'POST':
            picture_type = form.cleaned_data.get('picture_type')
            image_file = self.request.FILES.get('image')

            if picture_type and image_file:
                image = Image.open(image_file)
                file_name = MediaHelper.get_uuid_filename(image_file.name)

                # オリジナル画像の保存
                file_path = MediaHelper.get_upload_picture_path(self.property_location, file_name)
                ImageHelper.save_image(image, file_path, settings.ORIGINAL_IMAGE_SIZE)

                # サムネイル画像の生成・保存
                thumbnail_path = MediaHelper.get_picture_thumbnail_path(file_path)
                ImageHelper.save_image(image, thumbnail_path, settings.THUMBNAIL_IMAGE_SIZE)

                # DBモデルへの登録
                data = PropertyLocationPicture()
                data.property_location = self.property_location
                data.picture_type = picture_type
                data.file_name = file_name
                data.cache_name_thumb = MediaHelper.get_uuid_filename(file_name)
                data.cache_name_s = MediaHelper.get_uuid_filename(file_name)
                data.cache_name_m = MediaHelper.get_uuid_filename(file_name)
                data.cache_name_l = MediaHelper.get_uuid_filename(file_name)
                data.cache_name_org = MediaHelper.get_uuid_filename(file_name)
                data.is_publish_web = True
                data.priority = 100

                data.created_at = timezone.now()
                data.created_user = self.user
                data.updated_at = timezone.now()
                data.updated_user = self.user

                data.save()
                self.property_location_picture = data
                messages.success(self.request, '所在地画像を追加しました。')
            else:
                messages.error(self.request, '画像情報の取得に失敗しました。')
                return self.form_invalid(form)

        return super().form_valid(form)
