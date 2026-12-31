"""
-*- coding: utf-8 -*-
@File  : __init__.py
@Author: 61ackPink
@Time : 2026/12/31 16:18
@Desc : 用户服务层
"""

from .user import create_user, create_root

__all__ = [
    "create_user",
    "create_root",
]