# Pagination 通用分页组件

提供统一的数据分页、参数解析、数量限制及越界异常处理。

## 1. 导入组件

```python
from estrella.common.pagination import paginate
```

## 2. 分页参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| page | int / str | 1 | 当前页码 |
| page_size | int / str | 20 | 每页数量，最大 100 |

## 3. 基本使用

```python
items = list(range(1, 101))

# 默认分页
result = paginate(items)

# 指定分页参数
result = paginate(items, {"page": 2, "page_size": 5})

# 接口分页
result = paginate(items, request.query_params)
```

## 4. 返回结构

```json
{
    "items": [6, 7, 8, 9, 10],
    "pagination": {
        "page": 2,
        "page_size": 5,
        "total": 100,
        "total_pages": 20
    }
}
```

## 5. 业务接口使用示例

```python
users = User.objects.all().order_by("id")

result = paginate(users, request.query_params)

result["items"] = UserSerializer(
    result["items"],
    many=True,
).data

return success(data=result)
```

## 6. 异常处理

| 场景 | 业务状态码 | HTTP |
|---|---|---|
| 参数类型错误 | 10001 | 400 |
| 页码小于 1 | 10001 | 400 |
| 每页数量小于 1 | 10001 | 400 |
| 页码超出范围 | 10003 | 404 |

## 7. 使用规范

- QuerySet 分页前必须明确排序。
- 分页器只处理 page 和 page_size 参数。
- 超过最大分页数量时自动限制为 100。
- 分页器不负责业务数据序列化。
- 分页器不负责 HTTP 响应封装。
- 分页异常统一使用 BusinessException。

## 8. 自动化测试

在 backend 目录执行：

```bash
python manage.py test estrella.common.pagination.tests -v 2
```