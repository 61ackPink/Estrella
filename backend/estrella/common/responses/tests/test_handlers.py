"""
-*- coding: utf-8 -*-
@File  : test_handlers.py
@Author: 61ackPink
@Time : 2026/12/30 11:38
@Desc : 
"""

from unittest.mock import patch

from django.http import Http404
from django.test import SimpleTestCase, override_settings
from rest_framework import exceptions
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from estrella.common.responses import BusinessException, CommonCode
from estrella.common.responses.handlers import logger


class ExceptionTestView(APIView):
    """仅供测试使用的异常视图"""

    exception = None

    def get(self, request):
        raise self.exception


class ExceptionHandlerTests(SimpleTestCase):
    """全局异常处理器测试"""

    def setUp(self):
        self.factory = APIRequestFactory()

    def request_exception(self, exception):
        """模拟接口抛出异常"""
        request = self.factory.get("/")
        view = ExceptionTestView.as_view(exception=exception)
        response = view(request)
        response.render()
        return response

    def test_business_exception(self):
        """自定义业务异常"""
        response = self.request_exception(
            BusinessException(CommonCode.NOT_FOUND)
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["code"], 10003)
        self.assertEqual(response.data["message"], "资源不存在")

    def test_validation_error(self):
        """字段校验异常"""
        errors = {"username": ["用户名不能为空"]}

        response = self.request_exception(
            exceptions.ValidationError(errors)
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], 10001)
        self.assertEqual(response.data["errors"], errors)

    def test_non_field_error(self):
        """非字段校验异常"""
        response = self.request_exception(
            exceptions.ValidationError(["参数错误"])
        )

        self.assertEqual(
            response.data["errors"],
            {"non_field_errors": ["参数错误"]},
        )

    def test_exception_mapping(self):
        """验证内置异常与业务状态码的映射"""
        cases = [
            (exceptions.ParseError(), 400, 10002),
            (exceptions.NotFound(), 404, 10003),
            (Http404(), 404, 10003),
            (exceptions.MethodNotAllowed("POST"), 405, 10004),
            (exceptions.Throttled(), 429, 10005),
            (exceptions.NotAcceptable(), 406, 10007),
            (exceptions.UnsupportedMediaType("text/plain"), 415, 10008),
        ]

        for exc, status_code, code in cases:
            with self.subTest(exception=type(exc).__name__):
                response = self.request_exception(exc)

                self.assertEqual(response.status_code, status_code)
                self.assertEqual(response.data["code"], code)

    def test_throttled_header(self):
        """保留限流等待时间响应头"""
        response = self.request_exception(
            exceptions.Throttled(wait=60)
        )

        self.assertEqual(response["Retry-After"], "60")

    @override_settings(DEBUG=True)
    def test_unknown_exception_in_development(self):
        """开发环境抛出原始异常"""
        with self.assertRaises(RuntimeError):
            self.request_exception(RuntimeError("测试异常"))

    @override_settings(DEBUG=False)
    def test_unknown_exception_in_production(self):
        """生产环境隐藏异常详情并记录日志"""
        with patch.object(logger, "exception") as mock_logger:
            response = self.request_exception(
                RuntimeError("数据库内部错误")
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.data["code"], 10006)
        self.assertNotIn("数据库内部错误", str(response.data))

        mock_logger.assert_called_once()