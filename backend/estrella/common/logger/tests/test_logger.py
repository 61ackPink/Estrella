"""
-*- coding: utf-8 -*-
@File  : test_logger.py
@Author: 61ackPink
@Time : 2026/12/30 11:39
@Desc : 测试终端日志工具
"""

import logging

from django.test import SimpleTestCase

from estrella.common.logger import (
    SUCCESS_LEVEL,
    EstrellaLogger,
    get_logger,
    get_logging_config,
)


class LoggerTests(SimpleTestCase):
    """终端日志工具测试"""

    def test_get_logger(self):
        """获取日志适配器"""
        logger = get_logger("estrella.test")

        self.assertIsInstance(logger, EstrellaLogger)
        self.assertEqual(logger.name, "estrella.test")

    def test_success_level(self):
        """验证自定义日志等级"""
        self.assertEqual(SUCCESS_LEVEL, 25)
        self.assertEqual(logging.getLevelName(SUCCESS_LEVEL), "SUCCESS")

    def test_success_log(self):
        """验证成功日志输出"""
        logger = get_logger("estrella.test")

        with self.assertLogs("estrella.test", level="DEBUG") as logs:
            logger.success("操作成功")

        self.assertEqual(logs.records[0].levelno, SUCCESS_LEVEL)
        self.assertEqual(logs.records[0].getMessage(), "操作成功")

    def test_log_levels(self):
        """验证标准日志等级"""
        logger = get_logger("estrella.test")

        with self.assertLogs("estrella.test", level="DEBUG") as logs:
            logger.debug("调试")
            logger.info("信息")
            logger.warning("警告")
            logger.error("错误")
            logger.critical("严重错误")

        levels = [record.levelno for record in logs.records]

        self.assertEqual(
            levels,
            [
                logging.DEBUG,
                logging.INFO,
                logging.WARNING,
                logging.ERROR,
                logging.CRITICAL,
            ],
        )

    def test_development_config(self):
        """开发环境日志配置"""
        config = get_logging_config(debug=True)

        self.assertEqual(
            config["loggers"]["estrella"]["level"],
            "DEBUG",
        )
        self.assertTrue(config["handlers"]["console"]["show_path"])
        self.assertTrue(config["handlers"]["console"]["rich_tracebacks"])

    def test_production_config(self):
        """生产环境日志配置"""
        config = get_logging_config(debug=False)

        self.assertEqual(
            config["loggers"]["estrella"]["level"],
            "INFO",
        )
        self.assertFalse(config["handlers"]["console"]["show_path"])
        self.assertFalse(config["handlers"]["console"]["rich_tracebacks"])

    def test_disable_locals(self):
        """异常堆栈禁止展示局部变量"""
        for debug in (True, False):
            with self.subTest(debug=debug):
                config = get_logging_config(debug=debug)

                self.assertFalse(
                    config["handlers"]["console"]["tracebacks_show_locals"]
                )

    def test_disable_propagation(self):
        """禁止日志向上重复传递"""
        config = get_logging_config()

        self.assertFalse(config["loggers"]["estrella"]["propagate"])

    def test_business_logger(self):
        """下游业务模块自动接入项目日志"""
        logger = get_logger("business.apps.vehicles")

        self.assertEqual(
            logger.name,
            "estrella.business.apps.vehicles",
        )

    def test_avoid_duplicate_prefix(self):
        """避免重复添加项目名前缀"""
        logger = get_logger("estrella.apps.users")

        self.assertEqual(logger.name, "estrella.apps.users")

    def test_script_logger(self):
        """独立脚本接入项目日志"""
        logger = get_logger("__main__")

        self.assertEqual(logger.name, "estrella.__main__")