"""用户创建输入和详情输出测试。"""

from django.test import SimpleTestCase

from estrella.apps.users.api.serializers import UserCreateSerializer, UserDetailSerializer
from estrella.apps.users.models import User


class UserSerializersTest(SimpleTestCase):
    def setUp(self):
        self.data = {"username": "demo", "email": "demo@example.com", "password": "Demo@123"}

    def test_optional_nickname_and_write_only_password(self):
        serializer = UserCreateSerializer(data=self.data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["nickname"], "")
        self.assertEqual(serializer.validated_data["password"], self.data["password"])
        self.assertNotIn("password", serializer.data)

    def test_required_fields(self):
        serializer = UserCreateSerializer(data={})
        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), set(self.data))

    def test_invalid_fields(self):
        for field, value in (
            ("email", "bad"), ("username", "a" * 31), ("nickname", "张" * 51),
            ("password", "a" * 65), ("password", ""), ("password", None),
        ):
            with self.subTest(field=field, value=value):
                serializer = UserCreateSerializer(data={**self.data, field: value})
                self.assertFalse(serializer.is_valid())
                self.assertIn(field, serializer.errors)

    def test_password_whitespace_preserved_for_service(self):
        password = " Demo@123 "
        serializer = UserCreateSerializer(data={**self.data, "password": password})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["password"], password)

    def test_reject_unknown_fields(self):
        extra = {"is_root": True, "status": "active", "email_verified_at": None, "extra": 1}
        serializer = UserCreateSerializer(data={**self.data, **extra})
        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), set(extra))

    def test_detail_is_read_only_and_excludes_password(self):
        user = User(username="demo", nickname="演示", status=User.Status.ACTIVE, password="hidden-hash")
        serializer = UserDetailSerializer(user)
        self.assertTrue(all(field.read_only for field in serializer.fields.values()))
        data = serializer.data
        self.assertNotIn("password", data)
        self.assertNotIn(user.password, data.values())
        self.assertEqual(data["display_name"], "演示")
        self.assertEqual(data["status_display"], "正常")
        self.assertFalse(data["is_email_verified"])
