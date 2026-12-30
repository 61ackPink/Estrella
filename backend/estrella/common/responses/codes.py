"""
-*- coding: utf-8 -*-
@File  : codes.py
@Author: 61ackPink
@Time : 2026/12/30 09:29
@Desc : 业务状态码定义
"""

from enum import Enum, unique

from rest_framework import status


class BaseCode(Enum):
    """业务状态码基类"""

    def __new__(cls, code: int, message: str, http_status: int):
        """
        obj.value 默认是整个元组
        手动创建枚举对象，把obj._value_ 设置为code，
        这样 .value的值就不是整个元组，而是code
        """
        obj = object.__new__(cls)
        obj._value_ = code
        return obj

    def __init__(self, code: int, message: str, http_status: int):
        self.message = message
        self.status = http_status

    @property
    def code(self) -> int:
        return self.value


@unique
class CommonCode(BaseCode):
    """公共业务状态码"""

    SUCCESS = (0, "操作成功", status.HTTP_200_OK)

    VALIDATION_ERROR = (10001, "参数校验失败", status.HTTP_400_BAD_REQUEST)
    INVALID_REQUEST = (10002, "请求格式错误", status.HTTP_400_BAD_REQUEST)
    NOT_FOUND = (10003, "资源不存在", status.HTTP_404_NOT_FOUND)
    METHOD_NOT_ALLOWED = (10004, "请求方法不允许", status.HTTP_405_METHOD_NOT_ALLOWED)
    THROTTLED = (10005, "请求过于频繁", status.HTTP_429_TOO_MANY_REQUESTS)
    INTERNAL_ERROR = (10006, "服务器内部错误", status.HTTP_500_INTERNAL_SERVER_ERROR)
    NOT_ACCEPTABLE = (10007, "无法提供请求的响应格式", status.HTTP_406_NOT_ACCEPTABLE)
    UNSUPPORTED_MEDIA_TYPE = (10008, "不支持的请求数据格式", status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

