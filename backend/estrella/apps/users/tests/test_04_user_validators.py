"""用户字段校验测试。"""

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from estrella.apps.users.validators import (
    validate_email,
    validate_nickname,
    validate_password,
    validate_username,
)


class UserValidatorsTest(SimpleTestCase):
    def assert_invalid(self, validator, values):
        for value in values:
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validator(value)

    def test_username_boundaries(self):
        for name in ("Ab_1", "a" * 30):
            validate_username(name)
        self.assert_invalid(validate_username, (None, 1234, "", "abc", "a" * 31))

    def test_username_format(self):
        self.assert_invalid(validate_username, ("1abc", "_abc", "ab-c", "ab c", "user@", "用户名称"))

    def test_nickname(self):
        validate_nickname("")
        validate_nickname("张" * 50)
        self.assert_invalid(validate_nickname, (None, 123, "张" * 51))

    def test_email_format(self):
        validate_email("user+demo@example.com")
        self.assert_invalid(validate_email, (None, 123, "", "user", "@example.com", "a b@example.com"))

    def test_email_length(self):
        domain = ".".join(["a" * 63, "b" * 63, "c" * 57, "com"])
        address = "u" * 64 + "@" + domain
        self.assertEqual(len(address), 254)
        validate_email(address)
        self.assert_invalid(validate_email, (address + "x",))

    def test_password_boundaries(self):
        validate_password("Demo@123")
        validate_password("Ab12" * 16)
        self.assert_invalid(validate_password, (None, 12345678, "", "Abc1234", "a" * 65))

    def test_password_whitespace(self):
        self.assert_invalid(validate_password, (
            " Demo@123", "Demo@123 ", "Demo 1234", "Demo\t1234", "Demo\n1234", "Demo\u30001234",
        ))

    def test_weak_passwords_ignore_case(self):
        self.assert_invalid(validate_password, ("12345678", "PaSsWoRd", "QWERTY123", "11111111"))
