# Responses 统一响应组件

提供统一的 API 响应格式、业务状态码、业务异常及全局异常处理能力。

## 1. 响应结构

```json
{
    "code": 0,
    "message": "操作成功",
    "data": null,
    "errors": null
}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| code | Integer | 业务状态码，0 表示成功 |
| message | String | 响应提示信息 |
| data | Object / Array / Null | 业务数据 |
| errors | Object / Null | 详细错误信息 |

## 2. 导入组件

```python
from estrella.common.responses import (
    BaseCode,
    CommonCode,
    BusinessException,
    success,
    error,
)
```

## 3. 成功响应

```python
# 默认成功响应
return success()

# 返回业务数据
return success(data=user_data)

# 自定义消息
return success(data=user_data, message="查询成功")

# 自定义 HTTP 状态码
return success(data=user_data, message="创建成功", status=201)
```

仅允许使用支持响应体的 2xx 状态码。

## 4. 失败响应

```python
# 默认错误消息
return error(CommonCode.NOT_FOUND)

# 自定义错误消息
return error(CommonCode.NOT_FOUND, message="用户不存在")

# 参数校验错误
return error(
    CommonCode.VALIDATION_ERROR,
    errors={"username": ["用户名不能为空"]},
)
```

## 5. 业务异常

业务服务层通过 BusinessException 抛出异常，
由全局异常处理器统一生成响应。

```python
raise BusinessException(CommonCode.NOT_FOUND)
```

```python
raise BusinessException(
    CommonCode.NOT_FOUND,
    message="用户不存在",
)
```

## 6. 公共状态码

| 业务码 | 枚举名称 | HTTP | 说明 |
|---|---|---|---|
| 0 | SUCCESS | 200 | 操作成功 |
| 10001 | VALIDATION_ERROR | 400 | 参数校验失败 |
| 10002 | INVALID_REQUEST | 400 | 请求格式错误 |
| 10003 | NOT_FOUND | 404 | 资源不存在 |
| 10004 | METHOD_NOT_ALLOWED | 405 | 请求方法不允许 |
| 10005 | THROTTLED | 429 | 请求过于频繁 |
| 10006 | INTERNAL_ERROR | 500 | 服务器内部错误 |
| 10007 | NOT_ACCEPTABLE | 406 | 无法提供请求的响应格式 |
| 10008 | UNSUPPORTED_MEDIA_TYPE | 415 | 不支持的请求数据格式 |

## 7. 状态码分配规范

| 编号范围 | 所属模块 |
|---|---|
| 0 | 操作成功 |
| 10000 ~ 10999 | 公共异常 |
| 11000 ~ 11999 | 用户管理 |
| 12000 ~ 12999 | 身份认证 |
| 13000 ~ 13999 | 权限管理 |
| 14000 ~ 14999 | 日志管理 |
| 15000 ~ 19999 | 基础模块预留 |
| 20000 ~ 99999 | 下游业务模块 |

## 8. 自定义业务状态码

各模块独立维护自己的 codes.py，并继承 BaseCode。

```python
from enum import unique

from rest_framework import status

from estrella.common.responses import BaseCode


@unique
class UserCode(BaseCode):
    """用户模块状态码"""

    USER_NOT_FOUND = (11001, "用户不存在", status.HTTP_404_NOT_FOUND)
    USER_DISABLED = (11002, "用户已禁用", status.HTTP_403_FORBIDDEN)
```

使用示例：

```python
raise BusinessException(UserCode.USER_NOT_FOUND)
```

## 9. 开发规范

- 视图层使用 success()、error() 返回统一响应。
- 业务层使用 BusinessException 抛出业务异常。
- 禁止在业务代码中直接硬编码业务状态码。
- 自定义状态码必须使用 @unique 并遵守编号分配规范。
- 前端根据 code 判断业务结果，message 仅用于展示。
- 禁止向客户端返回敏感信息或内部异常堆栈。
- 文件下载、流式响应、无响应体请求不使用统一 JSON 封装。

## 10. 自动化测试

在 backend 目录执行：

```bash
python manage.py test estrella.common.responses.tests -v 2
```