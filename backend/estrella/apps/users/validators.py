"""
-*- coding: utf-8 -*-
@File  : validators.py
@Author: 61ackPink
@Time : 2026/12/31 16:11
@Desc : 用户校验组件
"""

import re

from django.core.exceptions import ValidationError
from django.core.validators import validate_email as django_validate_email


# ==================== 用户名 ====================

USERNAME_PATTERN = re.compile(r"[a-zA-Z][a-zA-Z0-9_]{3,29}")


def validate_username(username: str) -> None:
    """校验用户名"""

    if not isinstance(username, str) or not username:
        raise ValidationError("用户名不能为空")

    if not 4 <= len(username) <= 30:
        raise ValidationError("用户名长度必须为4～30个字符")

    if not USERNAME_PATTERN.fullmatch(username):
        raise ValidationError("用户名必须以英文字母开头，仅允许字母、数字和下划线")


# ==================== 昵称 ====================

def validate_nickname(nickname: str) -> None:
    """校验昵称"""

    if not isinstance(nickname, str):
        raise ValidationError("昵称必须是字符串")

    if len(nickname) > 50:
        raise ValidationError("昵称不能超过50个字符")


# ==================== 邮箱 ====================

def validate_email(email: str) -> None:
    """校验邮箱"""

    if not isinstance(email, str) or not email:
        raise ValidationError("邮箱不能为空")

    if len(email) > 254:
        raise ValidationError("邮箱不能超过254个字符")

    try:
        django_validate_email(email)
    except ValidationError:
        raise ValidationError("邮箱格式不正确") from None


# ==================== 密码 ====================

def validate_password(password: str) -> None:
    """校验密码"""

    if not isinstance(password, str) or not password:
        raise ValidationError("密码不能为空")

    if not 8 <= len(password) <= 64:
        raise ValidationError("密码长度必须为8～64个字符")

    if any(ch.isspace() for ch in password):
        raise ValidationError("密码不能包含空白字符")

    weak_password = {"12345678", "password", "qwerty123", "11111111"}
    if password.lower() in weak_password:
        raise ValidationError("密码过于简单")