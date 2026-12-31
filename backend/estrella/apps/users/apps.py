"""
-*- coding: utf-8 -*-
@File  : apps.py
@Author: 61ackPink
@Time : 2026/12/31 11:11
@Desc : 用户应用配置
"""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    name = "estrella.apps.users"
    verbose_name = "用户管理"