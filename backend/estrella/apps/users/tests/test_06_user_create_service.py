"""管理员创建普通用户的服务测试。"""

from unittest.mock import patch

from django.db import IntegrityError
from django.test import TestCase

from estrella.apps.users.codes import UserCode
from estrella.apps.users.models import User, UserProfile
from estrella.apps.users.services import create_user
from estrella.common.responses import BusinessException, CommonCode


class UserCreateServiceTest(TestCase):
    def setUp(self):
        self.data = {
            "username": "DemoUser",
            "email": "Demo@Example.com",
            "password": "Demo@123",
        }

    def test_create_account_and_profile(self):
        user = create_user(**self.data, nickname="  测试  ")
        user.refresh_from_db()
        self.assertEqual(user.nickname, "测试")
        self.assertEqual(user.status, User.Status.ACTIVE)
        self.assertFalse(user.is_root)
        self.assertIsNone(user.email_verified_at)
        self.assertNotEqual(user.password, self.data["password"])
        self.assertTrue(user.check_password(self.data["password"]))
        self.assertIsNotNone(user.password_changed_at)
        self.assertEqual(UserProfile.objects.get().user_id, user.pk)

    def test_normalize_before_saving(self):
        user = create_user(**{**self.data, "username": "  DemoUser ", "email": " Demo@Example.com "})
        user.refresh_from_db()
        self.assertEqual(user.username, "demouser")
        self.assertEqual(user.email, "demo@example.com")
        self.assertEqual(user.nickname, "")

    def test_collect_all_validation_errors(self):
        with self.assertRaises(BusinessException) as caught:
            create_user(username="  ", email="bad", password="short", nickname="张" * 51)
        self.assertEqual(caught.exception.code, CommonCode.VALIDATION_ERROR)
        self.assertEqual(set(caught.exception.errors), {"username", "email", "password", "nickname"})
        self.assertFalse(User.objects.exists())
        self.assertFalse(UserProfile.objects.exists())

    def test_password_is_not_trimmed(self):
        with self.assertRaises(BusinessException) as caught:
            create_user(**{**self.data, "password": " Demo@123 "})
        self.assertIn("password", caught.exception.errors)
        self.assertFalse(User.objects.exists())

    def test_reject_privileged_arguments(self):
        for field, value in (("is_root", True), ("status", User.Status.DISABLED)):
            with self.subTest(field=field), self.assertRaises(TypeError):
                create_user(**self.data, **{field: value})
        self.assertFalse(User.objects.exists())

    def test_normalized_conflicts(self):
        create_user(**self.data)
        cases = (
            (" DEMOUSER ", "other@example.com", UserCode.USERNAME_EXISTS),
            ("other", " DEMO@EXAMPLE.COM ", UserCode.EMAIL_EXISTS),
        )
        for username, email, expected in cases:
            with self.subTest(username=username):
                with self.assertRaises(BusinessException) as caught:
                    create_user(username=username, email=email, password=self.data["password"])
                self.assertEqual(caught.exception.code, expected)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(UserProfile.objects.count(), 1)

    def test_profile_failure_rolls_back_account(self):
        with patch.object(UserProfile.objects, "create", side_effect=IntegrityError(1048, "资料写入失败")):
            with self.assertRaises(IntegrityError) as caught:
                create_user(**self.data)
        self.assertEqual(caught.exception.args[0], 1048)
        self.assertFalse(User.objects.exists())
        self.assertFalse(UserProfile.objects.exists())

    def test_mysql_duplicate_after_precheck(self):
        # 模拟预查时没有冲突，写入时另一个请求已经占用了用户名。
        with patch("estrella.apps.users.services.user.username_exists", side_effect=[False, True]), \
                patch.object(User, "save", side_effect=IntegrityError(1062, "Duplicate entry")):
            with self.assertRaises(BusinessException) as caught:
                create_user(**self.data)
        self.assertEqual(caught.exception.code, UserCode.USERNAME_EXISTS)
        self.assertFalse(UserProfile.objects.exists())

    def test_unconfirmed_duplicate_is_not_misreported(self):
        with patch.object(User, "save", side_effect=IntegrityError(1062, "Unknown key")):
            with self.assertRaises(IntegrityError):
                create_user(**self.data)
