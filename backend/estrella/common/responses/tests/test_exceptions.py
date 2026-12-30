"""
-*- coding: utf-8 -*-
@File  : test_exceptions.py
@Author: 61ackPink
@Time : 2026/12/30 11:37
@Desc : 自定义业务异常测试
"""

from django.test import SimpleTestCase

from estrella.common.responses import BusinessException, CommonCode


class BusinessExceptionTests(SimpleTestCase):
    """业务异常测试"""

    def test_default_exception(self):
        """默认业务异常"""
        exc = BusinessException(CommonCode.NOT_FOUND)

        self.assertIs(exc.code, CommonCode.NOT_FOUND)
        self.assertEqual(exc.message, "资源不存在")
        self.assertIsNone(exc.errors)

    def test_custom_message(self):
        """自定义异常消息"""
        exc = BusinessException(
            CommonCode.NOT_FOUND,
            message="用户不存在",
        )

        self.assertEqual(exc.message, "用户不存在")

    def test_exception_errors(self):
        """携带错误详情"""
        errors = {"username": ["用户名不能为空"]}

        exc = BusinessException(
            CommonCode.VALIDATION_ERROR,
            errors=errors,
        )

        self.assertEqual(exc.errors, errors)

    def test_exception_string(self):
        """异常转换为字符串"""
        exc = BusinessException(CommonCode.NOT_FOUND)

        self.assertEqual(str(exc), "资源不存在")

    def test_reject_success_code(self):
        """业务异常禁止使用成功状态码"""
        with self.assertRaises(ValueError):
            BusinessException(CommonCode.SUCCESS)
