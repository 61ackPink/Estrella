"""用户名和邮箱存在性查询。"""

from django.test import TestCase

from estrella.apps.users.models import User
from estrella.apps.users.queries import email_exists, username_exists


class UserQueriesTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User(username="DemoUser", email="Demo@Example.com", status=User.Status.DISABLED)
        user.set_password(None)
        user.save()

    def test_disabled_user_still_occupies_username(self):
        self.assertTrue(username_exists("demouser"))

    def test_disabled_user_still_occupies_email(self):
        self.assertTrue(email_exists("demo@example.com"))

    def test_username_requires_exact_match(self):
        self.assertFalse(username_exists("demo"))
        self.assertFalse(username_exists("missing"))

    def test_email_requires_exact_match(self):
        self.assertFalse(email_exists("emo@example.com"))
        self.assertFalse(email_exists("other@example.com"))
