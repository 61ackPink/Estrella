"""
-*- coding: utf-8 -*-
@File  : codes.py
@Author: 61ackPink
@Time : 2026/12/31 16:09
@Desc : 用户模块业务状态码
"""

from enum import unique

from rest_framework import status

from estrella.common.responses import BaseCode


@unique
class UserCode(BaseCode):
    """用户模块业务状态码"""

    # ==================== 用户创建 ====================
    USERNAME_EXISTS = (11001, "用户名已存在", status.HTTP_409_CONFLICT)
    EMAIL_EXISTS = (11002, "邮箱已存在", status.HTTP_409_CONFLICT)
    # ==================== 超级管理员 ====================
    ROOT_ALREADY_EXISTS = (11003, "超级管理员已存在，不能重复初始化", status.HTTP_409_CONFLICT)
