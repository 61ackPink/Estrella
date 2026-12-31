"""
-*- coding: utf-8 -*-
@File  : test_02_user_profile_model.py
@Author: 61ackPink
@Time : 2026/12/31 15:32
@Desc : 用户资料模型测试
"""

from datetime import date

from django.db import IntegrityError, transaction
from django.test import TestCase

from estrella.apps.users.models import User, UserProfile


class UserProfileModelTest(TestCase):
    """用户资料模型测试"""

    def setUp(self):
        """创建测试用户及个人资料"""
        self.user = User(
            username="testuser",
            email="test@example.com",
        )
        self.user.set_password("Test123456")
        self.user.save()

        self.profile = UserProfile.objects.create(user=self.user)

    def test_create_profile(self):
        """测试创建用户资料"""
        profile = UserProfile.objects.get(pk=self.profile.pk)

        self.assertIsNotNone(profile.pk)
        self.assertEqual(profile.user, self.user)

    def test_default_values(self):
        """测试字段默认值"""
        self.assertEqual(self.profile.real_name, "")
        self.assertEqual(self.profile.phone, "")
        self.assertEqual(self.profile.gender, "")
        self.assertIsNone(self.profile.birthday)
        self.assertEqual(self.profile.bio, "")

    def test_update_profile(self):
        """测试修改用户资料"""
        self.profile.real_name = "张三"
        self.profile.phone = "13800000000"
        self.profile.gender = UserProfile.Gender.MALE
        self.profile.birthday = date(2000, 1, 1)
        self.profile.bio = "这是个人简介"
        self.profile.save()
        self.profile.refresh_from_db()

        self.assertEqual(self.profile.real_name, "张三")
        self.assertEqual(self.profile.phone, "13800000000")
        self.assertEqual(self.profile.gender, UserProfile.Gender.MALE)
        self.assertEqual(self.profile.birthday, date(2000, 1, 1))
        self.assertEqual(self.profile.bio, "这是个人简介")

    def test_user_one_to_one(self):
        """测试一个用户只能拥有一份资料"""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                UserProfile.objects.create(user=self.user)

    def test_reverse_relation(self):
        """测试通过用户反向查询个人资料"""
        user = User.objects.get(pk=self.user.pk)

        self.assertEqual(user.profile, self.profile)

    def test_gender_display(self):
        """测试性别中文名称"""
        cases = [
            (UserProfile.Gender.MALE, "男"),
            (UserProfile.Gender.FEMALE, "女"),
            (UserProfile.Gender.OTHER, "其他"),
        ]

        for gender, expected in cases:
            with self.subTest(gender=gender):
                self.profile.gender = gender
                self.assertEqual(
                    self.profile.get_gender_display(),
                    expected,
                )

    def test_delete_user_cascade_profile(self):
        """测试删除用户时级联删除个人资料"""
        profile_id = self.profile.pk

        self.user.delete()

        self.assertFalse(
            UserProfile.objects.filter(pk=profile_id).exists()
        )

    def test_delete_profile_keep_user(self):
        """测试删除个人资料不会删除用户"""
        user_id = self.user.pk

        self.profile.delete()

        self.assertTrue(
            User.objects.filter(pk=user_id).exists()
        )

    def test_timestamps(self):
        """测试创建时间和更新时间"""
        self.assertIsNotNone(self.profile.created_at)
        self.assertIsNotNone(self.profile.updated_at)
        self.assertGreaterEqual(
            self.profile.updated_at,
            self.profile.created_at,
        )

    def test_str(self):
        """测试用户资料字符串表示"""
        self.assertEqual(str(self.profile), "testuser")