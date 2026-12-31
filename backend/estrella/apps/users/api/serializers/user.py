"""
-*- coding: utf-8 -*-
@File  : user.py
@Author: 61ackPink
@Time : 2026/12/31 16:37
@Desc : 用户相关序列化
"""

from rest_framework import serializers

from estrella.apps.users.models import User


class UserCreateSerializer(serializers.Serializer):
    """创建用户请求参数"""

    username = serializers.CharField(
        max_length=30,
        label="用户名",
    )
    email = serializers.EmailField(
        max_length=254,
        label="邮箱",
    )
    password = serializers.CharField(
        max_length=64,
        write_only=True,
        trim_whitespace=False,
        label="密码",
    )
    nickname = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        default="",
        label="昵称",
    )

    def to_internal_value(self, data):
        """禁止提交未定义的字段"""
        if isinstance(data, dict):
            unknown_fields = set(data) - set(self.fields)

            if unknown_fields:
                raise serializers.ValidationError({
                    field: ["不允许提交该字段"]
                    for field in sorted(unknown_fields)
                })

        return super().to_internal_value(data)


class UserDetailSerializer(serializers.ModelSerializer):
    """用户详情"""

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
        label="账户状态名称",
    )
    display_name = serializers.CharField(
        read_only=True,
        label="显示名称",
    )
    is_email_verified = serializers.BooleanField(
        read_only=True,
        label="邮箱是否已验证",
    )

    class Meta:
        model = User

        fields = (
            "id",
            "username",
            "nickname",
            "display_name",
            "email",
            "status",
            "status_display",
            "is_root",
            "is_email_verified",
            "email_verified_at",
            "last_login_at",
            "password_changed_at",
            "created_at",
            "updated_at",
        )

        read_only_fields = fields
