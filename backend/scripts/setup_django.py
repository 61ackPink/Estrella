"""
-*- coding: utf-8 -*-
@File  : setup_django.py
@Author: 61ackPink
@Time : 2026/12/30 15:08
@Desc : 初始化Django环境
"""

import os
import sys
from pathlib import Path

import django


def setup():
    """初始化 Django 开发环境"""

    # 获取 backend 目录
    base_dir = Path(__file__).resolve().parents[1]

    # 让 Python 能找到项目中的模块
    sys.path.insert(0, str(base_dir))

    # 指定开发环境
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings.development"

    # 初始化 Django
    django.setup()