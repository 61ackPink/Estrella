"""
-*- coding: utf-8 -*-
@File  : user.py
@Author: 61ackPink
@Time : 2026/12/31 16:19
@Desc : 用户创建服务
"""

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from estrella.common.responses import BusinessException, CommonCode

from estrella.apps.users.codes import UserCode
from estrella.apps.users.models import User, UserProfile
from estrella.apps.users.queries import (
    email_exists,
    username_exists,
    root_exists,
)
from estrella.apps.users.validators import (
    validate_email,
    validate_nickname,
    validate_password,
    validate_username,
)


def _validate_user_data(
        *,
        username: str,
        email: str,
        password: str,
        nickname: str,
) -> None:
    """校验用户数据"""

    errors = {}

    validators = {
        "username": (validate_username, username),
        "email": (validate_email, email),
        "password": (validate_password, password),
        "nickname": (validate_nickname, nickname),
    }

    for field, (validator, value) in validators.items():
        try:
            validator(value)
        except ValidationError as exc:
            errors[field] = exc.messages

    if errors:
        raise BusinessException(
            CommonCode.VALIDATION_ERROR,
            errors=errors,
        )


def _check_user_conflict(*, username: str, email: str) -> None:
    """检查用户名和邮箱是否已被使用"""

    if username_exists(username):
        raise BusinessException(UserCode.USERNAME_EXISTS)

    if email_exists(email):
        raise BusinessException(UserCode.EMAIL_EXISTS)


def _create_user(
        *,
        username: str,
        email: str,
        password: str,
        nickname: str = "",
        status: User.Status,
        is_root: bool = False,
) -> User:
    """创建用户及个人资料"""

    # 统一处理输入格式，密码保留原始内容
    if isinstance(username, str):
        username = username.strip().lower()

    if isinstance(email, str):
        email = email.strip().lower()

    if isinstance(nickname, str):
        nickname = nickname.strip()

    # 校验用户数据
    _validate_user_data(username=username, email=email, password=password, nickname=nickname)

    # 提前检查用户名和邮箱是否重复
    _check_user_conflict(username=username, email=email)

    # 构建用户对象
    user = User(
        username=username,
        email=email,
        nickname=nickname,
        status=status,
        is_root=is_root,
    )

    # 设置密码
    user.set_password(password)

    try:
        # 用户和个人资料必须同时创建成功
        with transaction.atomic():
            user.save()
            UserProfile.objects.create(user=user)

    except IntegrityError as exc:
        # MySQL 1062 表示唯一约束冲突
        if exc.args and exc.args[0] == 1062:
            _check_user_conflict(
                username=username,
                email=email,
            )

        # 其他数据库异常继续向上抛出
        raise

    return user


def create_user(
        *,
        username: str,
        email: str,
        password: str,
        nickname: str = "",
) -> User:
    """管理员创建普通用户"""

    return _create_user(
        username=username,
        email=email,
        password=password,
        nickname=nickname,
        status=User.Status.ACTIVE,
        is_root=False,
    )


def create_root(
        *,
        username: str,
        email: str,
        password: str,
) -> User:
    """初始化首位超级管理员"""

    if root_exists():
        raise BusinessException(UserCode.ROOT_ALREADY_EXISTS)

    return _create_user(
        username=username,
        email=email,
        password=password,
        status=User.Status.ACTIVE,
        is_root=True,
    )
