"""
-*- coding: utf-8 -*-
@File  : test_03_user_review_model.py
@Author: 61ackPink
@Time : 2026/12/31 15:32
@Desc : 用户审核模型测试
"""

from django.db.models.deletion import ProtectedError
from django.test import TestCase

from estrella.apps.users.models import User, UserReview


class UserReviewModelTest(TestCase):
    """用户审核记录模型测试"""

    def setUp(self):
        """创建测试用户、审核人及审核记录"""
        self.user = User(
            username="testuser",
            email="test@example.com",
        )
        self.user.set_password("Test123456")
        self.user.save()

        self.reviewer = User(
            username="admin",
            email="admin@example.com",
            status=User.Status.ACTIVE,
            is_root=True,
        )
        self.reviewer.set_password("Admin123456")
        self.reviewer.save()

        self.review = UserReview.objects.create(
            user=self.user,
            reviewer=self.reviewer,
            action=UserReview.Action.APPROVE,
            previous_status=User.Status.PENDING,
            new_status=User.Status.ACTIVE,
        )

    def test_create_review(self):
        """测试创建审核记录"""
        review = UserReview.objects.get(pk=self.review.pk)

        self.assertIsNotNone(review.pk)
        self.assertEqual(review.user, self.user)
        self.assertEqual(review.reviewer, self.reviewer)
        self.assertEqual(review.action, UserReview.Action.APPROVE)

    def test_review_status(self):
        """测试审核前后的状态记录"""
        self.assertEqual(
            self.review.previous_status,
            User.Status.PENDING,
        )
        self.assertEqual(
            self.review.new_status,
            User.Status.ACTIVE,
        )

    def test_default_reason(self):
        """测试审核原因默认为空字符串"""
        self.assertEqual(self.review.reason, "")

    def test_reject_review(self):
        """测试审核拒绝记录"""
        review = UserReview.objects.create(
            user=self.user,
            reviewer=self.reviewer,
            action=UserReview.Action.REJECT,
            previous_status=User.Status.PENDING,
            new_status=User.Status.REJECTED,
            reason="用户资料不完整",
        )

        self.assertEqual(review.action, UserReview.Action.REJECT)
        self.assertEqual(review.new_status, User.Status.REJECTED)
        self.assertEqual(review.reason, "用户资料不完整")

    def test_reapprove_review(self):
        """测试重新审核通过记录"""
        review = UserReview.objects.create(
            user=self.user,
            reviewer=self.reviewer,
            action=UserReview.Action.REAPPROVE,
            previous_status=User.Status.REJECTED,
            new_status=User.Status.ACTIVE,
            reason="已重新核实用户信息",
        )

        self.assertEqual(review.action, UserReview.Action.REAPPROVE)
        self.assertEqual(review.previous_status, User.Status.REJECTED)
        self.assertEqual(review.new_status, User.Status.ACTIVE)

    def test_user_reverse_relation(self):
        """测试查询用户被审核的记录"""
        reviews = self.user.reviews.all()

        self.assertEqual(reviews.count(), 1)
        self.assertEqual(reviews.first(), self.review)

    def test_reviewer_reverse_relation(self):
        """测试查询审核人执行的审核记录"""
        reviews = self.reviewer.performed_reviews.all()

        self.assertEqual(reviews.count(), 1)
        self.assertEqual(reviews.first(), self.review)

    def test_multiple_reviews(self):
        """测试一个用户可以拥有多条审核记录"""
        UserReview.objects.create(
            user=self.user,
            reviewer=self.reviewer,
            action=UserReview.Action.REAPPROVE,
            previous_status=User.Status.REJECTED,
            new_status=User.Status.ACTIVE,
        )

        self.assertEqual(self.user.reviews.count(), 2)
        self.assertEqual(self.reviewer.performed_reviews.count(), 2)

    def test_delete_user_protected(self):
        """测试存在审核记录时不能删除被审核用户"""
        with self.assertRaises(ProtectedError):
            self.user.delete()

        self.assertTrue(
            User.objects.filter(pk=self.user.pk).exists()
        )

    def test_delete_reviewer_protected(self):
        """测试存在审核记录时不能删除审核人"""
        with self.assertRaises(ProtectedError):
            self.reviewer.delete()

        self.assertTrue(
            User.objects.filter(pk=self.reviewer.pk).exists()
        )

    def test_action_display(self):
        """测试审核动作中文名称"""
        cases = [
            (UserReview.Action.APPROVE, "审核通过"),
            (UserReview.Action.REJECT, "审核拒绝"),
            (UserReview.Action.REAPPROVE, "重新通过"),
        ]

        for action, expected in cases:
            with self.subTest(action=action):
                self.review.action = action
                self.assertEqual(
                    self.review.get_action_display(),
                    expected,
                )

    def test_created_at(self):
        """测试审核时间自动生成"""
        self.assertIsNotNone(self.review.created_at)

    def test_str(self):
        """测试审核记录字符串表示"""
        self.assertEqual(str(self.review), "testuser - 审核通过")