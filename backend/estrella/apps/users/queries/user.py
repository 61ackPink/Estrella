"""
-*- coding: utf-8 -*-
@File  : user.py
@Author: 61ackPink
@Time : 2026/12/31 16:16
@Desc : 用户相关查询
"""

from estrella.apps.users.models import User


def username_exists(username: str) -> bool:
    """判断用户名是否已存在"""
    return User.objects.filter(username=username).exists()


def email_exists(email: str) -> bool:
    """判断邮箱是否已存在"""
    return User.objects.filter(email=email).exists()

def root_exists() -> bool:
    """判断是否已存在超级管理员"""
    return User.objects.filter(is_root=True).exists()