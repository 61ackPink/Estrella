"""
-*- coding: utf-8 -*-
@File  : user.py
@Author: 61ackPink
@Time : 2026/12/31 11:25
@Desc : 用户模型
"""

from django.contrib.auth.hashers import check_password, make_password
from django.db import models
from django.utils import timezone

from estrella.config import DB_TABLE_PREFIX


class User(models.Model):
    """用户账户"""

    class Status(models.TextChoices):
        PENDING = "pending", "待审核"
        ACTIVE = "active", "正常"
        REJECTED = "rejected", "已拒绝"
        DISABLED = "disabled", "已禁用"

    # ==================== 基本信息 ====================
    username = models.CharField(max_length=30, unique=True, verbose_name="用户名")
    nickname = models.CharField(max_length=50, blank=True, default="", verbose_name="昵称")
    email = models.EmailField(max_length=254, unique=True, verbose_name="邮箱")
    password = models.CharField(max_length=128, verbose_name="密码")

    # ==================== 账户状态 ====================
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name="账户状态")
    is_root = models.BooleanField(default=False, verbose_name="超级管理员")

    # ==================== 时间信息 ====================
    email_verified_at = models.DateTimeField(null=True, blank=True, verbose_name="邮箱验证时间")
    last_login_at = models.DateTimeField(null=True, blank=True, verbose_name="最后登录时间")
    password_changed_at = models.DateTimeField(null=True, blank=True, verbose_name="密码修改时间")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = f"{DB_TABLE_PREFIX}_users_user"
        verbose_name = "用户"
        verbose_name_plural = "用户"

    @property
    def is_authenticated(self):
        """兼容 DRF 身份判断"""
        return True

    @property
    def is_active(self):
        """账户是否正常"""
        return self.status == self.Status.ACTIVE

    @property
    def is_email_verified(self):
        """邮箱是否已验证"""
        return self.email_verified_at is not None

    @property
    def display_name(self):
        """优先显示昵称，没有昵称就显示用户名"""
        return self.nickname or self.username

    def set_password(self, raw_password):
        """设置密码并记录修改时间"""
        self.password = make_password(raw_password)
        self.password_changed_at = timezone.now()

    def check_password(self, raw_password):
        """校验密码"""
        return check_password(raw_password, self.password)

    def save(self, *args, **kwargs):
        """统一处理用户名和邮箱格式"""
        self.username = self.username.strip().lower()
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username
