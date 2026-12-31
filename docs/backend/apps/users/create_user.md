# Users 创建普通用户

`create_user()` 供已获授权的管理流程调用。它创建一个状态正常、邮箱未验证的普通账户，并同步创建一份空白[用户资料](models.md#3-userprofile-用户资料)。

**当前接口状态**　`POST /api/users/` 已注册，视图使用 `DenyAll`，请求会返回 HTTP 403。服务函数本身不检查操作者权限。开发调试可在 Django Shell 中直接调用服务。

## 1. 基本使用

在 `backend` 目录执行 `python manage.py shell`，再运行以下代码。示例会写入当前数据库，重复执行会触发唯一性检查。

```python
from getpass import getpass

from estrella.apps.users.services import create_user
from estrella.common.responses import BusinessException

try:
    user = create_user(
        username="DemoUser",
        email="Demo@Example.com",
        password=getpass("请输入测试密码："),
        nickname="演示用户",
    )
except BusinessException as exc:
    print(exc.code.code, exc.message, exc.errors)
else:
    print(user.pk, user.username, user.status, user.profile.pk)
```

成功时返回 `User` 实例。示例中的用户名保存为 `demouser`，邮箱保存为 `demo@example.com`。

## 2. 参数规则

所有参数均按关键字传入。

| 参数 | 必填 | 规则 |
|---|---|---|
| username | 是 | 4～30 个字符，以英文字母开头，仅允许英文字母、数字和下划线 |
| email | 是 | 合法邮箱地址，最多 254 个字符 |
| password | 是 | 8～64 个字符，不允许任何空白字符 |
| nickname | 否 | 最多 50 个字符，默认空字符串 |

服务会去除用户名、邮箱和昵称的首尾空白，并将用户名、邮箱转为小写。密码保留原始输入，当前忽略大小写拒绝 `12345678`、`password`、`qwerty123`、`11111111`。

调用方不能指定 `is_root`、`status` 或 `email_verified_at`。创建结果固定为 `is_root=False`、`status=active`、`email_verified_at=None`，与 User 模型的默认待审核状态不同。

## 3. 写入和异常处理

服务先校验字段并检查用户名、邮箱是否重复，再通过 `User.set_password()` 生成密码哈希。用户和资料在同一事务中保存，资料创建失败时用户写入也会回滚。

| 业务码 | 对应 HTTP 状态 | 含义 |
|---|---|---|
| 10001 | 400 | 参数校验失败，字段详情见 errors |
| 11001 | 409 | 用户名已存在 |
| 11002 | 409 | 邮箱已存在 |

直接调用服务时捕获 `BusinessException`。用户名和邮箱同时重复时，优先报告用户名冲突。已禁用的账户仍占用用户名和邮箱。无法确认属于这两类冲突的数据库异常会继续抛出。

## 4. 接口约定

路由名称为 `users:create`。以下内容描述权限检查通过后的行为，可通过接口测试验证。当前直接请求仍会被拒绝。

```http
POST /api/users/ HTTP/1.1
Content-Type: application/json

{
  "username": "DemoUser",
  "email": "demo@example.com",
  "password": "ExampleOnly@2026",
  "nickname": "演示用户"
}
```

输入序列化器拒绝未声明的字段。创建成功后返回 HTTP 201，并使用[统一响应](../../common/responses.md)封装结果。成功响应示例：

```json
{
  "code": 0,
  "message": "用户创建成功",
  "data": {
    "id": 1,
    "username": "demouser",
    "nickname": "演示用户",
    "display_name": "演示用户",
    "email": "demo@example.com",
    "status": "active",
    "status_display": "正常",
    "is_root": false,
    "is_email_verified": false,
    "email_verified_at": null,
    "last_login_at": null,
    "password_changed_at": "2026-12-31T10:00:00Z",
    "created_at": "2026-12-31T10:00:00Z",
    "updated_at": "2026-12-31T10:00:00Z"
  },
  "errors": null
}
```

返回数据不包含密码、密码哈希或个人资料。校验失败时，`errors` 按字段返回错误列表。

## 5. 自动化测试

在 `backend` 目录执行：

```bash
python manage.py test estrella.apps.users.tests -v 2 --keepdb
```

接口测试先验证默认权限拒绝请求，再在独立测试请求中临时放行，检查创建结果、参数错误和唯一性冲突。无需修改正式视图权限。
