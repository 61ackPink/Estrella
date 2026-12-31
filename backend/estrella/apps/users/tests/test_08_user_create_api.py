"""通过项目根路由验证创建用户接口。"""

from unittest.mock import patch

from django.urls import reverse
from rest_framework.permissions import AllowAny
from rest_framework.test import APITestCase

from estrella.apps.users.api.views import UserCreateView
from estrella.apps.users.codes import UserCode
from estrella.apps.users.models import User, UserProfile
from estrella.common.responses import CommonCode


class UserCreateApiTest(APITestCase):
    def setUp(self):
        self.url = reverse("users:create")
        self.data = {"username": "DemoUser", "email": "Demo@Example.com", "password": "Demo@123"}

    def post_allowed(self, data):
        # 仅在本次请求内放行，其他测试继续使用真实权限。
        with patch.object(UserCreateView, "permission_classes", [AllowAny]):
            return self.client.post(self.url, data, format="json")

    def test_default_permission_denies_request(self):
        self.assertEqual(self.url, "/api/users/")
        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.exists())
        self.assertFalse(UserProfile.objects.exists())

    def test_create_user(self):
        response = self.post_allowed(self.data)
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(set(body), {"code", "message", "data", "errors"})
        self.assertEqual(body["code"], 0)
        self.assertEqual(body["message"], "用户创建成功")
        self.assertIsNone(body["errors"])
        user = User.objects.get(pk=body["data"]["id"])
        self.assertEqual(user.profile.user_id, user.pk)
        self.assertEqual(body["data"]["username"], "demouser")
        self.assertEqual(body["data"]["email"], "demo@example.com")
        self.assertEqual(body["data"]["status"], "active")
        self.assertFalse(body["data"]["is_root"])
        self.assertNotIn("password", body["data"])
        self.assertNotIn(self.data["password"], response.content.decode())
        self.assertNotIn(user.password, response.content.decode())

    def test_reject_privileged_fields(self):
        response = self.post_allowed({**self.data, "is_root": True, "status": "active"})
        self.assertEqual(response.status_code, 400)
        body = response.json()
        self.assertEqual(body["code"], CommonCode.VALIDATION_ERROR.code)
        self.assertEqual(set(body["errors"]), {"is_root", "status"})
        self.assertFalse(User.objects.exists())

    def test_serializer_and_service_errors(self):
        for field, value in (("email", "bad"), ("username", "1demo"), ("password", "PASSWORD"),
                             ("password", " Demo@123")):
            with self.subTest(field=field, value=value):
                response = self.post_allowed({**self.data, field: value})
                self.assertEqual(response.status_code, 400)
                body = response.json()
                self.assertEqual(body["code"], CommonCode.VALIDATION_ERROR.code)
                self.assertIsNone(body["data"])
                self.assertIn(field, body["errors"])
        self.assertFalse(User.objects.exists())
        self.assertFalse(UserProfile.objects.exists())

    def test_conflicts_return_409(self):
        self.assertEqual(self.post_allowed(self.data).status_code, 201)
        for changes, expected in (
            ({"email": "other@example.com"}, UserCode.USERNAME_EXISTS),
            ({"username": "other"}, UserCode.EMAIL_EXISTS),
        ):
            with self.subTest(changes=changes):
                response = self.post_allowed({**self.data, **changes})
                self.assertEqual(response.status_code, 409)
                body = response.json()
                self.assertEqual(body["code"], expected.code)
                self.assertIsNone(body["data"])
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(UserProfile.objects.count(), 1)
