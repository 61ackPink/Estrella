"""
-*- coding: utf-8 -*-
@File  : production.py
@Author: 61ackPink
@Time : 2026/12/29 13:59
@Desc : 生产环境配置
"""
from django.core.exceptions import ImproperlyConfigured

from .base import *
from .env import get_required_env

from estrella.common.utils.logger import get_logging_config


# 关闭调试
DEBUG = False

# 生产环境日志
LOGGING = get_logging_config(debug=DEBUG)

# Django 检查的是请求发往哪个后端主机。只填域名或 IP，不带协议、端口和路径。
# 例如 "api.example.com, admin.example.com" 会拆成两个主机名。
ALLOWED_HOSTS = [
    host.strip()
    for host in get_required_env("DJANGO_ALLOWED_HOSTS").split(",")
    if host.strip()
]

# 只填逗号也能通过字符串非空检查，但拆开后一个主机都没有，所以这里再检查一次。
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "DJANGO_ALLOWED_HOSTS 至少需要配置一个有效主机"
    )
