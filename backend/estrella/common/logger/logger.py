"""
-*- coding: utf-8 -*-
@File  : logger.py
@Author: 61ackPink
@Time : 2026/12/30 11:05
@Desc : 控制台日志
"""

import logging

from rich.console import Console
from rich.theme import Theme

# 自定义成功日志等级，介于 INFO 和 WARNING 之间
SUCCESS_LEVEL = 25
logging.addLevelName(SUCCESS_LEVEL, "SUCCESS")

# 日志颜色
LOG_THEME = Theme({
    "logging.level.debug": "dim white",
    "logging.level.info": "cyan",
    "logging.level.success": "bold green",
    "logging.level.warning": "bold yellow",
    "logging.level.error": "bold red",
    "logging.level.critical": "bold white on red",
})


class EstrellaLogger(logging.LoggerAdapter):
    """Estrella 日志适配器"""

    def success(self, msg, *args, stacklevel=1, **kwargs):
        """成功日志"""
        self.log(
            SUCCESS_LEVEL,
            msg,
            *args,
            stacklevel=stacklevel + 1,
            **kwargs,
        )


def get_logging_config(debug: bool = False) -> dict:
    """生成 Django 日志配置"""

    return {
        "version": 1,
        "disable_existing_loggers": False,

        # 日志输出格式
        "formatters": {
            "standard": {
                "format": "%(name)s | %(message)s",
            },
        },

        # 日志输出方式
        "handlers": {
            "console": {
                "class": "rich.logging.RichHandler",
                "console": Console(theme=LOG_THEME),
                "formatter": "standard",

                # 时间显示
                "show_time": True,
                "log_time_format": "%Y-%m-%d %H:%M:%S",
                "omit_repeated_times": False,

                # 日志等级和源码位置
                "show_level": True,
                "show_path": debug,

                # 异常堆栈
                "rich_tracebacks": debug,
                "tracebacks_show_locals": False,

                # 禁止将日志内容解析为 Rich 标记
                "markup": False,
            },
        },

        # 项目日志
        "loggers": {
            "estrella": {
                "handlers": ["console"],
                "level": "DEBUG" if debug else "INFO",
                "propagate": False,
            },
        },
    }


def get_logger(name: str) -> EstrellaLogger:
    """获取当前模块的日志对象"""

    # 非 Estrella 模块统一纳入项目日志管理
    if name != "estrella" and not name.startswith("estrella."):
        name = f"estrella.{name}"

    return EstrellaLogger(logging.getLogger(name), {})
