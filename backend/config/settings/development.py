"""
-*- coding: utf-8 -*-
@File  : development.py
@Author: 61ackPink
@Time : 2026/12/29 13:59
@Desc : 开发环境配置
"""
from .base import *

from estrella.common.utils.logger import get_logging_config

# 开启调试
DEBUG = True

# 开发环境日志
LOGGING = get_logging_config(debug=DEBUG)

# 本机可以用主机名、IPv4 或 IPv6 访问。这个列表不会改变 runserver 监听的地址。
ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "[::1]",
]
