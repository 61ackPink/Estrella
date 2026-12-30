"""
-*- coding: utf-8 -*-
@File  : test_codes.py
@Author: 61ackPink
@Time : 2026/12/30 11:30
@Desc : 状态码测试
"""
from enum import unique

from django.test import SimpleTestCase

from estrella.common.responses import BaseCode, CommonCode


class CommonCodeTests(SimpleTestCase):
    """公共业务状态码测试"""

    def test_success_code(self):
        """验证成功状态码的各项属性"""
        code = CommonCode.SUCCESS

        self.assertEqual(code.code, 0)
        self.assertEqual(code.message, "操作成功")
        self.assertEqual(code.status, 200)

    def test_code_lookup(self):
        """通过业务编号反向获取枚举成员"""
        self.assertIs(CommonCode(10001), CommonCode.VALIDATION_ERROR)

    def test_invalid_code_lookup(self):
        """不存在的业务编号应抛出异常"""
        with self.assertRaises(ValueError):
            CommonCode(99999)

    def test_duplicate_code(self):
        """禁止枚举成员使用重复的业务编号"""
        with self.assertRaises(ValueError):
            @unique
            class DuplicateCode(BaseCode):
                FIRST = (10001, "错误一", 400)
                SECOND = (10001, "错误二", 404)

    def test_common_code_range(self):
        """公共错误编号必须在约定范围内"""
        for code in CommonCode:
            if code is CommonCode.SUCCESS:
                continue

            with self.subTest(code=code.name):
                self.assertGreaterEqual(code.code, 10000)
                self.assertLessEqual(code.code, 10999)

    def test_error_http_status(self):
        """错误枚举必须对应 4xx 或 5xx 状态码"""
        for code in CommonCode:
            if code is CommonCode.SUCCESS:
                continue

            with self.subTest(code=code.name):
                self.assertGreaterEqual(code.status, 400)
                self.assertLess(code.status, 600)
