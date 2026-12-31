"""
-*- coding: utf-8 -*-
@File  : user.py
@Author: 61ackPink
@Time : 2026/12/31 17:06
@Desc : 用户视图
"""

from rest_framework import status
from rest_framework.permissions import BasePermission
from rest_framework.views import APIView

from estrella.common.responses import success

from estrella.apps.users.api.serializers import (
    UserCreateSerializer,
    UserDetailSerializer,
)
from estrella.apps.users.services import create_user


class DenyAll(BasePermission):
    """认证和权限模块完成前，禁止访问"""

    def has_permission(self, request, view):
        return False


class UserCreateView(APIView):
    """管理员创建用户"""

    permission_classes = [DenyAll]

    def post(self, request):
        # 校验请求参数
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 创建用户
        user = create_user(**serializer.validated_data)

        # 序列化用户信息
        data = UserDetailSerializer(user).data

        # 返回创建结果
        return success(
            data=data,
            message="用户创建成功",
            status=status.HTTP_201_CREATED,
        )
