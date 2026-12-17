"""
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
"""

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
from property.models import Property, PropertyPicture
from property.forms import UploadPropertyPictureForm


class UploadPropertyPictureView(FormView):
    """
    物件画像アップロードビュー
    """
    form_class = UploadPropertyPictureForm
    template_name = 'property/upload_property_picture.html'
    success_url = reverse_lazy('property_index')

    def __init__(self, **kwargs):
        self.user = None
        self.property = None
        self.property_picture = None
        self.back_url = None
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

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        if self.property_picture:
            if self.back_url and url_has_allowed_host_and_scheme(
                url=self.back_url,
                allowed_hosts={self.request.get_host()},
                require_https=self.request.is_secure(),
            ):
                return self.back_url
            return reverse_lazy(
                'property_property',
                kwargs={'oid': self.property.oid}
            ) + '?page=pictures_page#picture-anchor'

        return super().get_success_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.user
        if self.back_url:
            context['back_url'] = self.back_url
            context['escaped_back_url'] = escape_uri_path(self.back_url)
        context['property'] = self.property
        return context

    def form_valid(self, form):
        if settings.DEMO:
            messages.error(self.request, 'DEMOモードのため追加できません。')
            return redirect(self.get_success_url())

        if self.request.method == 'POST':
            if self.property and self.property.property_location:
                picture_type = form.cleaned_data.get('picture_type')
                upload_file = self.request.FILES.get('image')

                file_name = None
                if upload_file:
                    image = Image.open(upload_file)
                    file_name = MediaHelper.get_uuid_filename(upload_file.name)

                    file_path = MediaHelper.get_upload_picture_path(self.property.property_location, file_name)
                    ImageHelper.save_image(image, file_path, settings.ORIGINAL_IMAGE_SIZE)

                    thumbnail_path = MediaHelper.get_picture_thumbnail_path(file_path)
                    ImageHelper.save_image(image, thumbnail_path, settings.THUMBNAIL_IMAGE_SIZE)

                if picture_type and file_name:
                    data = PropertyPicture()
                    data.picture_type = picture_type
                    data.file_name = file_name
                    data.cache_name_thumb = MediaHelper.get_uuid_filename(file_name)
                    data.cache_name_s = MediaHelper.get_uuid_filename(file_name)
                    data.cache_name_m = MediaHelper.get_uuid_filename(file_name)
                    data.cache_name_l = MediaHelper.get_uuid_filename(file_name)
                    data.cache_name_org = MediaHelper.get_uuid_filename(file_name)
                    data.property_item = self.property
                    data.is_publish_web = True
                    data.priority = 100

                    data.created_at = timezone.now()
                    data.created_user = self.user
                    data.updated_at = timezone.now()
                    data.updated_user = self.user

                    data.save()
                    self.property_picture = data
                    messages.success(self.request, '画像を追加しました。')
                else:
                    messages.error(self.request, '画像の保存に失敗しました。')
                    return self.form_invalid(form)
            else:
                messages.error(self.request, '所在地情報が存在しません。')
                return self.form_invalid(form)

        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '入力内容に不備があります。')
        return super().form_invalid(form)
