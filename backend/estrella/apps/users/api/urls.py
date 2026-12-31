"""
-*- coding: utf-8 -*-
@File  : urls.py
@Author: 61ackPink
@Time : 2026/12/31 17:08
@Desc : 路由层
"""

from django.urls import path

from .views import UserCreateView


app_name = "users"

urlpatterns = [
    path("", UserCreateView.as_view(), name="create"),
]