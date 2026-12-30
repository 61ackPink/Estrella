"""
-*- coding: utf-8 -*-
@File  : response.py
@Author: 61ackPink
@Time : 2026/12/30 10:15
@Desc : 统一响应封装
"""

from rest_framework.response import Response
from rest_framework.status import is_success

from .codes import BaseCode, CommonCode


def success(
        data=None,
        message: str | None = None,
        status: int | None = None,
) -> Response:
    """成功响应"""

    if status is not None and not is_success(status):
        raise ValueError("成功响应必须使用 2xx 状态码")

    if status in (204, 205):
        raise ValueError("该状态码不允许返回响应体")

    code = CommonCode.SUCCESS

    return Response(
        data={
            "code": code.code,
            "message": message if message is not None else code.message,
            "data": data,
            "errors": None,
        },
        status=status if status is not None else code.status,
    )


def error(
        code: BaseCode,
        message: str | None = None,
        errors: dict | None = None,
) -> Response:
    """失败响应"""

    if code.code == 0:
        raise ValueError("失败响应不能使用成功状态码")

    return Response(
        data={
            "code": code.code,
            "message": message if message is not None else code.message,
            "data": None,
            "errors": errors,
        },
        status=code.status,
    )
