# Logger 终端日志组件

## 1. 终端日志工具

基于 Python logging 和 Rich 实现统一的终端日志输出。

### 1.1 基本使用

```python
from estrella.common.logger import get_logger

logger = get_logger(__name__)
```

### 1.2 日志等级

| 等级 | 数值 | 使用场景 |
|---|---|---|
| DEBUG | 10 | 开发调试 |
| INFO | 20 | 运行信息 |
| SUCCESS | 25 | 操作成功 |
| WARNING | 30 | 警告信息 |
| ERROR | 40 | 错误信息 |
| CRITICAL | 50 | 严重故障 |

### 1.3 使用示例

```python
logger.debug("正在查询用户信息")
logger.info("开始处理登录请求")
logger.success("用户登录成功")
logger.warning("登录凭证即将过期")
logger.error("用户登录失败")
logger.critical("数据库连接异常")
```

### 1.4 异常日志

在捕获异常时使用 logger.exception() 记录异常堆栈。

```python
try:
    result = 1 / 0
except ZeroDivisionError:
    logger.exception("计算过程中发生异常")
```

### 1.5 参数化日志

```python
logger.info("正在处理用户信息，用户ID=%s", user_id)
```

### 1.6 环境配置

| 配置项 | 开发环境 | 生产环境 |
|---|---|---|
| 最低日志等级 | DEBUG | INFO |
| 日志源码位置 | 显示 | 隐藏 |
| Rich 异常堆栈 | 开启 | 关闭 |
| 局部变量展示 | 关闭 | 关闭 |

通过 get_logger(__name__) 获取日志对象时，组件会自动将非 estrella
命名空间的模块纳入统一日志管理，下游业务无需额外配置。

### 1.7 使用规范

- 使用 get_logger(__name__) 获取日志对象。
- 禁止使用 print() 代替正式运行日志。
- 禁止记录明文密码、Token、密钥等敏感信息。
- 避免在多个调用层重复记录同一个异常。
- 终端日志与业务审计日志分别维护。

## 2. 自动化测试

在 backend 目录执行：

# 单独测试日志组件
```bash
python manage.py test estrella.common.logger.tests -v 2
```
# 测试全部公共组件
```bash
python manage.py test estrella.common -v 2
```