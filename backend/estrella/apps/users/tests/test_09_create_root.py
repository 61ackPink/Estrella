"""
@File  : test_09_create_root.py
@Desc  : 超级管理员初始化测试
"""

from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from estrella.apps.users.codes import UserCode
from estrella.apps.users.models import User, UserProfile
from estrella.apps.users.queries import root_exists
from estrella.apps.users.services import create_root, create_user
from estrella.common.responses import BusinessException, CommonCode


PASSWORD = "DemoRoot@2026"
GETPASS = "estrella.apps.users.management.commands.create_root.getpass"


class RootQueryTest(TestCase):
    """超级管理员存在性查询"""

    def test_empty_database(self):
        self.assertFalse(root_exists())

    def test_username_does_not_grant_root(self):
        create_user(username="root", email="ordinary@example.com", password=PASSWORD)
        self.assertFalse(root_exists())

    def test_disabled_root_still_exists(self):
        user = create_root(username="owner", email="owner@example.com", password=PASSWORD)
        self.assertTrue(root_exists())
        user.status = User.Status.DISABLED
        user.save(update_fields=["status", "updated_at"])
        self.assertTrue(root_exists())


class CreateRootServiceTest(TestCase):
    """首位超级管理员的业务规则"""

    def setUp(self):
        self.data = {"username": "Admin", "email": "Admin@Example.com", "password": PASSWORD}

    def test_create_root_alongside_ordinary_user(self):
        ordinary = create_user(username="guest", email="guest@example.com", password=PASSWORD)
        root = create_root(**self.data)
        root.refresh_from_db()
        ordinary.refresh_from_db()

        self.assertFalse(ordinary.is_root)
        self.assertTrue(root.is_root)
        self.assertEqual(root.status, User.Status.ACTIVE)
        self.assertEqual(root.username, "admin")
        self.assertEqual(root.email, "admin@example.com")
        self.assertEqual(root.nickname, "")
        self.assertIsNone(root.email_verified_at)
        self.assertNotEqual(root.password, PASSWORD)
        self.assertTrue(root.check_password(PASSWORD))
        self.assertIsNotNone(root.password_changed_at)
        self.assertEqual(root.profile.user_id, root.pk)
        self.assertEqual(User.objects.filter(is_root=True).count(), 1)

    def test_existing_root_blocks_another_account(self):
        root = create_root(**self.data)
        for status in (User.Status.ACTIVE, User.Status.DISABLED):
            with self.subTest(status=status):
                root.status = status
                root.save(update_fields=["status", "updated_at"])
                with self.assertRaises(BusinessException) as caught:
                    create_root(username="another", email="another@example.com", password=PASSWORD)
                self.assertEqual(caught.exception.code, UserCode.ROOT_ALREADY_EXISTS)
                self.assertEqual(User.objects.count(), 1)
                self.assertEqual(UserProfile.objects.count(), 1)

    def test_conflicts_do_not_promote_ordinary_user(self):
        ordinary = create_user(**self.data)
        for changes, expected in (
            ({"email": "other@example.com"}, UserCode.USERNAME_EXISTS),
            ({"username": "other"}, UserCode.EMAIL_EXISTS),
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(BusinessException) as caught:
                    create_root(**{**self.data, **changes})
                self.assertEqual(caught.exception.code, expected)
        ordinary.refresh_from_db()
        self.assertFalse(ordinary.is_root)
        self.assertEqual(User.objects.count(), 1)

    def test_invalid_input_creates_no_records(self):
        with self.assertRaises(BusinessException) as caught:
            create_root(username="1bad", email="bad", password="password")
        self.assertEqual(caught.exception.code, CommonCode.VALIDATION_ERROR)
        self.assertEqual(set(caught.exception.errors), {"username", "email", "password"})
        self.assertFalse(User.objects.exists())
        self.assertFalse(UserProfile.objects.exists())


class CreateRootCommandTest(TestCase):
    """模拟终端交互，使用真实的创建服务"""

    def setUp(self):
        self.stdout = StringIO()
        self.stderr = StringIO()

    def run_command(self, answers=("Admin", "Admin@Example.com"), passwords=(PASSWORD, PASSWORD)):
        with patch("builtins.input", side_effect=answers), patch(GETPASS, side_effect=passwords):
            call_command("create_root", stdout=self.stdout, stderr=self.stderr, no_color=True)

    def test_success(self):
        self.run_command()
        root = User.objects.get(is_root=True)
        self.assertTrue(root.check_password(PASSWORD))
        output = self.stdout.getvalue()
        self.assertIn("超级管理员创建成功", output)
        self.assertIn(f"用户ID：{root.pk}", output)
        self.assertIn("用户名：admin", output)
        self.assertIn("邮箱：admin@example.com", output)
        self.assertEqual(self.stderr.getvalue(), "")
        self.assertNotIn(PASSWORD, output)
        self.assertNotIn(root.password, output)

    def test_existing_root_rejected_before_prompt(self):
        create_root(username="admin", email="admin@example.com", password=PASSWORD)
        # 空输入序列可确保一旦命令尝试读取输入，测试立即失败。
        with self.assertRaisesMessage(CommandError, "超级管理员已存在"):
            self.run_command(answers=(), passwords=())
        self.assertEqual(User.objects.count(), 1)

    def test_password_mismatch(self):
        with self.assertRaisesMessage(CommandError, "两次输入的密码不一致"):
            self.run_command(passwords=(PASSWORD, "Different@2026"))
        self.assertFalse(User.objects.exists())
        self.assertFalse(UserProfile.objects.exists())

    def test_weak_password_reports_field_error(self):
        with self.assertRaisesMessage(CommandError, "参数校验失败"):
            self.run_command(passwords=("PaSsWoRd", "PaSsWoRd"))
        self.assertIn("password：密码过于简单", self.stderr.getvalue())
        self.assertNotIn("PaSsWoRd", self.stdout.getvalue() + self.stderr.getvalue())
        self.assertFalse(User.objects.exists())

    def test_username_conflict_becomes_command_error(self):
        create_user(username="admin", email="ordinary@example.com", password=PASSWORD)
        with self.assertRaisesMessage(CommandError, "用户名已存在"):
            self.run_command()
        self.assertFalse(root_exists())

    def test_interrupt_during_username_input(self):
        with self.assertRaisesMessage(CommandError, "已取消超级管理员初始化"):
            self.run_command(answers=(KeyboardInterrupt(),))
        self.assertFalse(User.objects.exists())

    def test_eof_during_password_confirmation(self):
        with self.assertRaisesMessage(CommandError, "已取消超级管理员初始化"):
            self.run_command(passwords=(PASSWORD, EOFError()))
        self.assertFalse(User.objects.exists())
