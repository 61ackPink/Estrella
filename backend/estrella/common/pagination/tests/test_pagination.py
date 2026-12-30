"""
-*- coding: utf-8 -*-
@File  : test_pagination.py
@Author: 61ackPink
@Time : 2026/12/30 14:42
@Desc : 通用分页器测试
"""

from django.http import QueryDict
from django.test import SimpleTestCase

from estrella.common.pagination import paginate
from estrella.common.responses import BusinessException, CommonCode


class PaginationTests(SimpleTestCase):
    """通用分页器测试"""

    def setUp(self):
        """准备 105 条测试数据"""
        self.items = list(range(1, 106))

    def test_default_pagination(self):
        """默认分页"""
        result = paginate(self.items)

        self.assertEqual(result["items"], list(range(1, 21)))
        self.assertEqual(result["pagination"], {
            "page": 1,
            "page_size": 20,
            "total": 105,
            "total_pages": 6,
        })

    def test_empty_params(self):
        """空参数使用默认分页配置"""
        result = paginate(self.items, {})

        self.assertEqual(result["pagination"]["page"], 1)
        self.assertEqual(result["pagination"]["page_size"], 20)
        self.assertEqual(len(result["items"]), 20)

    def test_custom_page_size(self):
        """自定义每页数量"""
        result = paginate(self.items, {"page_size": 10})

        self.assertEqual(result["items"], list(range(1, 11)))
        self.assertEqual(result["pagination"]["page_size"], 10)
        self.assertEqual(result["pagination"]["total_pages"], 11)

    def test_second_page(self):
        """获取第二页数据"""
        result = paginate(self.items, {"page": 2})

        self.assertEqual(result["pagination"]["page"], 2)
        self.assertEqual(result["items"], list(range(21, 41)))

    def test_string_params(self):
        """字符串参数自动转换为整数"""
        result = paginate(self.items, {
            "page": "2",
            "page_size": "10",
        })

        self.assertEqual(result["pagination"]["page"], 2)
        self.assertEqual(result["pagination"]["page_size"], 10)
        self.assertEqual(result["items"], list(range(11, 21)))

    def test_max_page_size(self):
        """超过最大分页数量时限制为 100"""
        result = paginate(self.items, {"page_size": 999})

        self.assertEqual(result["pagination"]["page_size"], 100)
        self.assertEqual(result["pagination"]["total_pages"], 2)
        self.assertEqual(len(result["items"]), 100)

    def test_last_page(self):
        """最后一页数据不足每页数量"""
        result = paginate(self.items, {"page": 6})

        self.assertEqual(result["pagination"]["page"], 6)
        self.assertEqual(result["items"], list(range(101, 106)))

    def test_empty_data(self):
        """空数据分页"""
        result = paginate([])

        self.assertEqual(result["items"], [])
        self.assertEqual(result["pagination"], {
            "page": 1,
            "page_size": 20,
            "total": 0,
            "total_pages": 1,
        })

    def test_invalid_page(self):
        """非法页码"""
        invalid_pages = (
            0, -1, "0", "-1", "abc", "",
            "1.5", None, 1.5, True, False,
        )

        for page in invalid_pages:
            with self.subTest(page=page):
                with self.assertRaises(BusinessException) as context:
                    paginate(self.items, {"page": page})

                self.assertIs(
                    context.exception.code,
                    CommonCode.VALIDATION_ERROR,
                )

    def test_invalid_page_size(self):
        """非法每页数量"""
        invalid_sizes = (
            0, -1, "0", "-1", "abc", "",
            "1.5", None, 1.5, True, False,
        )

        for size in invalid_sizes:
            with self.subTest(page_size=size):
                with self.assertRaises(BusinessException) as context:
                    paginate(self.items, {"page_size": size})

                self.assertIs(
                    context.exception.code,
                    CommonCode.VALIDATION_ERROR,
                )

    def test_page_out_of_range(self):
        """请求页码超出实际范围"""
        with self.assertRaises(BusinessException) as context:
            paginate(self.items, {"page": 999})

        self.assertIs(
            context.exception.code,
            CommonCode.NOT_FOUND,
        )
        self.assertEqual(
            context.exception.message,
            "请求的页码不存在",
        )

    def test_extra_params(self):
        """忽略与分页无关的业务参数"""
        result = paginate(self.items, {
            "page": 2,
            "page_size": 10,
            "username": "admin",
            "status": 1,
        })

        self.assertEqual(result["items"], list(range(11, 21)))
        self.assertEqual(result["pagination"]["page"], 2)

    def test_query_dict_params(self):
        """支持 Django 请求查询参数"""
        params = QueryDict("page=2&page_size=10&username=admin")

        result = paginate(self.items, params)

        self.assertEqual(result["items"], list(range(11, 21)))
        self.assertEqual(result["pagination"]["page"], 2)
        self.assertEqual(result["pagination"]["page_size"], 10)

    def test_return_structure(self):
        """验证分页结果结构"""
        result = paginate(self.items)

        self.assertEqual(
            set(result.keys()),
            {"items", "pagination"},
        )
        self.assertEqual(
            set(result["pagination"].keys()),
            {"page", "page_size", "total", "total_pages"},
        )