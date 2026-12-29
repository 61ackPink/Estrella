"""
-*- coding: utf-8 -*-
@File  : env.py
@Author: 61ackPink
@Time : 2026/12/29 14:46
@Desc : 环境变量读取与校验
"""

import os

from django.core.exceptions import ImproperlyConfigured


def get_required_env(name: str) -> str:
    """
    获取必填环境变量。

    :param name: 环境变量名称
    :return: 环境变量的值
    :raises ImproperlyConfigured: 环境变量不存在或为空
    """
    value = os.environ.get(name)

    if value is None or not value.strip():
        raise ImproperlyConfigured(f"环境变量 {name} 未配置或为空")

    # 只在判断空值时去掉空白。密码开头或结尾的空格可能有用，返回时保留原样。
    return value
