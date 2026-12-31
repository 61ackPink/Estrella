"""
-*- coding: utf-8 -*-
@File  : base.py
@Author: 61ackPink
@Time : 2026/12/29 13:58
@Desc : 公共配置
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from .env import get_required_env

# 项目根路径
BASE_DIR = Path(__file__).resolve().parents[2]

# 读取配置
load_dotenv(BASE_DIR / ".env")

# Django 密钥
SECRET_KEY = get_required_env("SECRET_KEY")

# 项目应用
INSTALLED_APPS = [
    # 第三方应用
    "rest_framework",

    # Estrella 基础应用
    "estrella.apps.users.apps.UsersConfig",

    # 业务扩展应用
]

# 中间件：请求进入视图前，依次经过这些中间件。响应返回时顺序相反。
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

# 根路由
ROOT_URLCONF = "config.urls"

# WSGI 服务入口
WSGI_APPLICATION = "config.wsgi.application"

# 数据库
DATABASES = {
    # 默认数据库
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": get_required_env("DB_NAME"),
        "USER": get_required_env("DB_USER"),
        "PASSWORD": get_required_env("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": int(os.getenv("DB_PORT", "3306")),
        "OPTIONS": {
            "charset": "utf8mb4",
        },
    }
}

# 项目语言
LANGUAGE_CODE = os.getenv("LANGUAGE_CODE", "zh-hans")
# 时区
TIME_ZONE = os.getenv("TIME_ZONE", "Asia/Shanghai")
# 国际化支持
USE_I18N = True
# 让 Django 使用带时区的时间，方便不同地区的用户查看同一条记录。
USE_TZ = True

# 模型默认主键类型
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# DRF
REST_FRAMEWORK = {
    # 仅使用 JSON 响应
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],

    # 目前没有认证类，也没有全局访问限制。开放业务接口前要补上认证和权限校验。
    "DEFAULT_AUTHENTICATION_CLASSES": [],

    # 未登录时 request.user 为 None，避免加载已移除的 Django Auth 匿名用户模型。
    "UNAUTHENTICATED_USER": None,

    # 全局异常处理器
    "EXCEPTION_HANDLER": "estrella.common.responses.handlers.exception_handler",
}
