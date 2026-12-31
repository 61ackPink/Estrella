"""
-*- coding: utf-8 -*-
@File  : test_01_user_model.py
@Author: 61ackPink
@Time : 2026/12/31 15:32
@Desc : 用户模型测试
"""

from django.db import IntegrityError, transaction
from django.test import TestCase

from estrella.apps.users.models import User


class UserModelTest(TestCase):
    """用户模型测试"""

    def setUp(self):
        """创建测试用户"""
        self.user = User(
            username="testuser",
            email="test@example.com",
        )
        self.user.set_password("Test123456")
        self.user.save()

    def test_create_user(self):
        """测试创建用户"""
        user = User.objects.get(pk=self.user.pk)

        self.assertIsNotNone(user.pk)
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.email, "test@example.com")

    def test_default_values(self):
        """测试字段默认值"""
        self.assertEqual(self.user.nickname, "")
        self.assertEqual(self.user.status, User.Status.PENDING)
        self.assertFalse(self.user.is_root)
        self.assertIsNone(self.user.email_verified_at)
        self.assertIsNone(self.user.last_login_at)

    def test_username_unique(self):
        """测试用户名不能重复"""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create(
                    username="testuser",
                    email="another@example.com",
                    password=self.user.password,
                )

    def test_email_unique(self):
        """测试邮箱不能重复"""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create(
                    username="anotheruser",
                    email="test@example.com",
                    password=self.user.password,
                )

    def test_username_normalization(self):
        """测试用户名自动去除首尾空格并转为小写"""
        self.user.username = "  NewUser  "
        self.user.save()
        self.user.refresh_from_db()

        self.assertEqual(self.user.username, "newuser")

    def test_email_normalization(self):
        """测试邮箱自动去除首尾空格并转为小写"""
        self.user.email = "  NewUser@Example.COM  "
        self.user.save()
        self.user.refresh_from_db()

        self.assertEqual(self.user.email, "newuser@example.com")

    def test_set_password(self):
        """测试密码经过哈希处理"""
        self.user.refresh_from_db()

        self.assertNotEqual(self.user.password, "Test123456")
        self.assertTrue(self.user.check_password("Test123456"))
        self.assertIsNotNone(self.user.password_changed_at)

    def test_check_wrong_password(self):
        """测试错误密码校验失败"""
        self.assertFalse(self.user.check_password("WrongPassword"))

    def test_change_password(self):
        """测试修改密码后旧密码失效"""
        old_password_hash = self.user.password
        old_changed_at = self.user.password_changed_at

        self.user.set_password("NewPassword123")
        self.user.save()
        self.user.refresh_from_db()

        self.assertNotEqual(self.user.password, old_password_hash)
        self.assertTrue(self.user.check_password("NewPassword123"))
        self.assertFalse(self.user.check_password("Test123456"))
        self.assertGreaterEqual(self.user.password_changed_at, old_changed_at)

    def test_is_authenticated(self):
        """测试用户身份属性"""
        self.assertTrue(self.user.is_authenticated)

    def test_is_active(self):
        """测试不同账户状态下的可用性"""
        cases = [
            (User.Status.PENDING, False),
            (User.Status.ACTIVE, True),
            (User.Status.REJECTED, False),
            (User.Status.DISABLED, False),
        ]

        for status, expected in cases:
            with self.subTest(status=status):
                self.user.status = status
                self.assertEqual(self.user.is_active, expected)

    def test_is_email_verified(self):
        """测试邮箱验证状态"""
        from django.utils import timezone

        self.assertFalse(self.user.is_email_verified)

        self.user.email_verified_at = timezone.now()

        self.assertTrue(self.user.is_email_verified)

    def test_display_name_without_nickname(self):
        """测试未设置昵称时显示用户名"""
        self.assertEqual(self.user.display_name, "testuser")

    def test_display_name_with_nickname(self):
        """测试设置昵称后优先显示昵称"""
        self.user.nickname = "测试用户"

        self.assertEqual(self.user.display_name, "测试用户")

    def test_status_display(self):
        """测试账户状态中文名称"""
        self.assertEqual(self.user.get_status_display(), "待审核")

        self.user.status = User.Status.ACTIVE

        self.assertEqual(self.user.get_status_display(), "正常")

    def test_timestamps(self):
        """测试创建时间和更新时间"""
        self.assertIsNotNone(self.user.created_at)
        self.assertIsNotNone(self.user.updated_at)
        self.assertGreaterEqual(self.user.updated_at, self.user.created_at)

    def test_str(self):
        """测试用户字符串表示"""
        self.assertEqual(str(self.user), "testuser")