"""
-*- coding: utf-8 -*-
@File  : exceptions.py
@Author: 61ackPink
@Time : 2026/12/30 10:36
@Desc : 自定义业务异常
"""

from .codes import BaseCode


class BusinessException(Exception):
    """业务异常"""

    def __init__(
        self,
        code: BaseCode,
        message: str | None = None,
        errors: dict | None = None,
    ):
        if code.code == 0:
            raise ValueError("业务异常不能使用成功状态码")

        self.code = code
        self.message = message if message is not None else code.message
        self.errors = errors

        super().__init__(self.message)