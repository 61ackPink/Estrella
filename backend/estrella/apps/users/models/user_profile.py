"""
-*- coding: utf-8 -*-
@File  : user_profile.py
@Author: 61ackPink
@Time : 2026/12/31 14:58
@Desc : 用户资料模型
"""

from django.db import models

from estrella.config import DB_TABLE_PREFIX


class UserProfile(models.Model):
    """用户资料"""

    class Gender(models.TextChoices):
        MALE = "male", "男"
        FEMALE = "female", "女"
        OTHER = "other", "其他"

    # ==================== 关联用户 ====================
    user = models.OneToOneField(
        "User",
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="所属用户",
    )

    # ==================== 基本资料 ====================
    real_name = models.CharField(max_length=50, blank=True, default="", verbose_name="真实姓名")
    # 头像预留，待开发 公共存储组件 后 接入
    # avatar = models.ImageField(upload_to="avatars/", blank=True, verbose_name="头像")
    phone = models.CharField(max_length=32, blank=True, default="", verbose_name="手机号码")
    gender = models.CharField(max_length=10, choices=Gender.choices, blank=True, default="", verbose_name="性别")
    birthday = models.DateField(null=True, blank=True, verbose_name="出生日期")
    bio = models.CharField(max_length=500, blank=True, default="", verbose_name="个人简介")

    # ==================== 时间信息 ====================
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = f"{DB_TABLE_PREFIX}_users_user_profile"
        verbose_name = "用户资料"
        verbose_name_plural = "用户资料"

    def __str__(self):
        return self.user.username