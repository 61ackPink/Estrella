"""
-*- coding: utf-8 -*-
@File  : test_response.py
@Author: 61ackPink
@Time : 2026/12/30 11:34
@Desc : 成功、失败、响应测试
"""

from django.test import SimpleTestCase

from estrella.common.responses import CommonCode, error, success


class SuccessResponseTests(SimpleTestCase):
    """成功响应测试"""

    def test_default_success(self):
        """默认成功响应"""
        response = success()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "code": 0,
            "message": "操作成功",
            "data": None,
            "errors": None,
        })

    def test_success_with_data(self):
        """返回业务数据"""
        data = {"id": 1, "username": "admin"}
        response = success(data=data)

        self.assertEqual(response.data["data"], data)

    def test_success_with_empty_list(self):
        """空列表应保留原始结构"""
        response = success(data=[])

        self.assertEqual(response.data["data"], [])

    def test_custom_message(self):
        """自定义成功消息"""
        response = success(message="用户创建成功")

        self.assertEqual(response.data["message"], "用户创建成功")

    def test_custom_status(self):
        """自定义成功状态码"""
        response = success(status=201)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["code"], 0)

    def test_invalid_status(self):
        """禁止使用非 2xx 状态码"""
        for status in (100, 301, 400, 404, 500):
            with self.subTest(status=status):
                with self.assertRaises(ValueError):
                    success(status=status)

    def test_status_without_body(self):
        """禁止使用不允许返回响应体的状态码"""
        for status in (204, 205):
            with self.subTest(status=status):
                with self.assertRaises(ValueError):
                    success(status=status)


class ErrorResponseTests(SimpleTestCase):
    """失败响应测试"""

    def test_default_error(self):
        """默认失败响应"""
        response = error(CommonCode.NOT_FOUND)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data, {
            "code": 10003,
            "message": "资源不存在",
            "data": None,
            "errors": None,
        })

    def test_custom_message(self):
        """自定义错误消息"""
        response = error(
            CommonCode.NOT_FOUND,
            message="用户不存在",
        )

        self.assertEqual(response.data["message"], "用户不存在")

    def test_validation_errors(self):
        """返回字段校验错误详情"""
        errors = {
            "username": ["用户名不能为空"],
            "password": ["密码长度不足"],
        }

        response = error(
            CommonCode.VALIDATION_ERROR,
            errors=errors,
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["code"], 10001)
        self.assertEqual(response.data["errors"], errors)

    def test_reject_success_code(self):
        """失败响应禁止使用成功状态码"""
        with self.assertRaises(ValueError):
            error(CommonCode.SUCCESS)
