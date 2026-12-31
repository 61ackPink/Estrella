"""
-*- coding: utf-8 -*-
@File  : create_root.py
@Author: 61ackPink
@Time : 2026/12/31 18:05
@Desc : 交互式创建系统首位超级管理员
"""

from getpass import getpass

from django.core.management.base import BaseCommand, CommandError

from estrella.common.responses import BusinessException
from estrella.apps.users.queries import root_exists
from estrella.apps.users.services import create_root


class Command(BaseCommand):
    """初始化超级管理员"""

    help = "交互式初始化 Estrella 首位超级管理员"

    def handle(self, *args, **options):
        # 避免用户输入全部信息后才发现已经初始化
        if root_exists():
            raise CommandError("超级管理员已存在，不能重复初始化")

        self.stdout.write(self.style.SUCCESS("Estrella 超级管理员初始化"))
        self.stdout.write("-" * 40)

        try:
            username = input("请输入用户名：")
            email = input("请输入邮箱：")
            password = getpass("请输入密码：")
            confirm_password = getpass("请再次输入密码：")

        except (KeyboardInterrupt, EOFError):
            raise CommandError("已取消超级管理员初始化") from None

        if password != confirm_password:
            raise CommandError("两次输入的密码不一致")

        try:
            user = create_root(
                username=username,
                email=email,
                password=password,
            )

        except BusinessException as exc:
            if exc.errors:
                for field, messages in exc.errors.items():
                    for message in messages:
                        self.stderr.write(
                            self.style.ERROR(f"{field}：{message}")
                        )

            raise CommandError(exc.message) from None

        self.stdout.write("-" * 40)
        self.stdout.write(self.style.SUCCESS("超级管理员创建成功"))
        self.stdout.write(f"用户ID：{user.pk}")
        self.stdout.write(f"用户名：{user.username}")
        self.stdout.write(f"邮箱：{user.email}")
        self.stdout.write(f"账户状态：{user.get_status_display()}")