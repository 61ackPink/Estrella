"""
-*- coding: utf-8 -*-
@File  : user_review.py
@Author: 61ackPink
@Time : 2026/12/31 15:18
@Desc : 用户审核模型
"""

from django.db import models

from estrella.config import DB_TABLE_PREFIX

from .user import User


class UserReview(models.Model):
    """用户审核记录"""

    class Action(models.TextChoices):
        APPROVE = "approve", "审核通过"
        REJECT = "reject", "审核拒绝"
        REAPPROVE = "reapprove", "重新通过"

    # ==================== 关联用户 ====================
    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="被审核用户",
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="performed_reviews",
        verbose_name="审核人",
    )

    # ==================== 审核信息 ====================
    action = models.CharField(max_length=16, choices=Action.choices, verbose_name="审核动作")
    previous_status = models.CharField(max_length=20, choices=User.Status.choices, verbose_name="审核前状态")
    new_status = models.CharField(max_length=20, choices=User.Status.choices, verbose_name="审核后状态")
    reason = models.CharField(max_length=500, blank=True, default="", verbose_name="审核原因")

    # ==================== 时间信息 ====================
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="审核时间")

    class Meta:
        db_table = f"{DB_TABLE_PREFIX}_users_user_review"
        verbose_name = "用户审核记录"
        verbose_name_plural = "用户审核记录"

    def __str__(self):
        return f"{self.user.username} - {self.get_action_display()}"