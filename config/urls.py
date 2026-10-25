"""Định tuyến gốc. UC của ai thì nằm trong ordering/urls.py của người đó."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("ordering.urls")),
]
