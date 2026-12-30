"""
-*- coding: utf-8 -*-
@File  : handlers.py
@Author: 61ackPink
@Time : 2026/12/30 10:40
@Desc : 全局异常处理器
"""

from django.conf import settings

from django.http import Http404
from rest_framework import exceptions
from rest_framework.views import (
    exception_handler as drf_exception_handler,
    set_rollback,
)

from .exceptions import BusinessException
from .response import error
from .codes import CommonCode
from estrella.common.utils.logger import get_logger

logger = get_logger(__name__)

# DRF 异常与业务状态码的对应关系
EXCEPTION_CODE_MAP = {
    exceptions.ValidationError: CommonCode.VALIDATION_ERROR,
    exceptions.ParseError: CommonCode.INVALID_REQUEST,
    exceptions.NotFound: CommonCode.NOT_FOUND,
    exceptions.MethodNotAllowed: CommonCode.METHOD_NOT_ALLOWED,
    exceptions.Throttled: CommonCode.THROTTLED,
    exceptions.NotAcceptable: CommonCode.NOT_ACCEPTABLE,
    exceptions.UnsupportedMediaType: CommonCode.UNSUPPORTED_MEDIA_TYPE,
    Http404: CommonCode.NOT_FOUND,
}


def exception_handler(exc, context):
    """全局异常处理器"""

    # 处理自定义业务异常
    if isinstance(exc, BusinessException):
        set_rollback()

        return error(
            code=exc.code,
            message=exc.message,
            errors=exc.errors,
        )

    # 先让 DRF 处理异常
    response = drf_exception_handler(exc, context)

    # DRF 无法处理的未知异常
    if response is None:
        # 开发环境保留原始异常，方便排查问题
        if settings.DEBUG:
            return None

        # 生产环境记录异常堆栈
        logger.exception("服务器内部异常")

        # 标记请求级事务回滚
        set_rollback()

        return error(CommonCode.INTERNAL_ERROR)

    # 查找对应的业务状态码
    for exception_type, code in EXCEPTION_CODE_MAP.items():
        if isinstance(exc, exception_type):
            errors = None

            # 保留参数校验的详细错误信息
            if isinstance(exc, exceptions.ValidationError):
                errors = response.data

                if not isinstance(errors, dict):
                    errors = {"non_field_errors": errors}

            # 只替换响应内容，保留原有 HTTP 状态码和响应头
            response.data = error(code=code, errors=errors).data

            return response

    # 暂未映射的异常保留 DRF 原始响应
    return response
