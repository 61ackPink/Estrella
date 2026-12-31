# Users 用户模型

用户模块维护账户、个人资料和注册审核记录。创建普通用户请使用 [create_user 服务](create_user.md)，它会在同一个事务中写入账户和资料。

## 1. 模型关系

| 模型 | 数据表 | 关系 |
|---|---|---|
| User | estrella_users_user | 账户主表 |
| UserProfile | estrella_users_user_profile | 每个用户最多一份资料 |
| UserReview | estrella_users_user_review | 每条记录关联被审核用户和审核人 |

三个模型的主键均为 Django 自动生成的 `BigAutoField`。表名前缀来自 `estrella.config.DB_TABLE_PREFIX`，已有迁移记录了完整表名。

```python
from estrella.apps.users.models import User, UserProfile, UserReview
```

## 2. User 用户账户

| 字段 | 类型 | 说明 |
|---|---|---|
| username | CharField(30) | 唯一，用于登录 |
| nickname | CharField(50) | 可选，默认空字符串 |
| email | EmailField(254) | 必填、唯一 |
| password | CharField(128) | 存放密码哈希，原始密码的长度限制见创建服务 |
| status | CharField(20) | 模型默认值为 pending |
| is_root | BooleanField | 超级管理员标识，默认 False |
| email_verified_at | DateTimeField | 邮箱验证时间，未验证时为 None |
| last_login_at | DateTimeField | 最后登录时间，可为空 |
| password_changed_at | DateTimeField | 最近一次设置密码的时间，可为空 |
| created_at / updated_at | DateTimeField | 创建时间、更新时间 |

| 枚举 | 存储值 | 显示名称 |
|---|---|---|
| User.Status.PENDING | pending | 待审核 |
| User.Status.ACTIVE | active | 正常 |
| User.Status.REJECTED | rejected | 已拒绝 |
| User.Status.DISABLED | disabled | 已禁用 |

```python
user = User.objects.get(username="demouser")
print(user.display_name)          # 有昵称时显示昵称，否则显示用户名
print(user.get_status_display())  # 状态的中文名称
print(user.is_active)             # 仅 ACTIVE 返回 True
print(user.is_email_verified)     # 邮箱验证时间是否已填写
```

- `is_authenticated` 对所有 User 实例均返回 True。它用于兼容 DRF，无法据此判断用户是否在线或当前请求是否通过认证。
- `set_password(raw_password)` 生成哈希并设置密码修改时间，不会自动保存或执行密码规则校验。`check_password(raw_password)` 返回校验结果。
- `save()` 会去除用户名和邮箱的首尾空白并转为小写。批量写入或 `QuerySet.update()` 会绕过这个方法。

## 3. UserProfile 用户资料

`user` 是一对一关联。直接调用 ORM 创建 User 不会自动创建资料。读取可能缺少资料的账户时，可以这样处理。

```python
user = User.objects.select_related("profile").get(username="demouser")
profile = getattr(user, "profile", None)
if profile is not None:
    print(profile.real_name, profile.get_gender_display())
```

| 字段 | 类型 | 说明 |
|---|---|---|
| real_name | CharField(50) | 真实姓名 |
| phone | CharField(32) | 联系电话，不要求唯一 |
| gender | CharField(10) | male、female、other 或空字符串 |
| birthday | DateField | 生日，默认 None |
| bio | CharField(500) | 个人简介 |
| created_at / updated_at | DateTimeField | 创建时间、更新时间 |

资料中的文本字段默认均为空字符串。当前没有头像字段，也未开放上传功能。

## 4. UserReview 用户审核记录

| 字段 | 说明 |
|---|---|
| user / reviewer | 被审核用户、审核人，均关联 User |
| action | approve 审核通过、reject 审核拒绝、reapprove 重新通过 |
| previous_status / new_status | 审核前后的账户状态，复用 User.Status |
| reason | 审核原因，最多 500 个字符，默认空字符串 |
| created_at | 审核时间 |

```python
# 该用户收到的审核记录
received = user.reviews.select_related("reviewer").order_by("-created_at", "-pk")

# 该用户作为审核人处理的记录
performed = user.performed_reviews.select_related("user").order_by("-created_at", "-pk")
```

写入审核记录不会自动修改账户状态。后续审核服务需在同一事务中校验状态、更新账户并追加记录。

业务上只允许禁用账户。通过 ORM 删除用户时，关联的审核记录会通过 `PROTECT` 阻止删除。没有审核记录时，关联资料会随用户级联删除。
