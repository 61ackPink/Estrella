# Estrella

Estrella 是一个基于 Django REST Framework 的通用基础工程，
为业务系统提供可复用的公共组件、用户认证、权限管理及日志管理能力。

## 技术栈

- Python 3.12
- Django 5.2
- Django REST Framework
- MySQL 8.0
- Vue 3（规划中）

## 功能进度

- [x] 基础工程搭建
- [x] 多环境配置
- [x] 统一响应及异常处理
- [x] 通用分页组件
- [x] 终端日志组件
- [ ] 用户管理
- [ ] 身份认证
- [ ] RBAC 权限管理
- [ ] 业务日志管理
- [ ] 前端管理系统

## 项目结构

```text
Estrella/
├── backend/          # 后端工程
├── frontend/         # 前端工程（规划中）
├── docs/             # 项目文档
├── CHANGELOG.md      # 版本记录
└── README.md
```

## 快速启动

### 安装依赖

```bash
cd backend
python -m pip install -r requirements.txt
```

### 配置环境变量

```bash
cp .env.example .env
```

提前创建 MySQL 数据库及专属账户，填写 .env 中的 Django 密钥和数据库配置。

### 启动服务

```bash
python manage.py check
python manage.py runserver
```

### 自动化测试

```bash
python manage.py test estrella.common -v 2
```

## 组件文档

- [统一响应与异常处理](docs/backend/common/responses.md)
- [通用分页组件](docs/backend/common/pagination.md)
- [终端日志组件](docs/backend/common/logger.md)

## 更新记录

详见 [CHANGELOG.md](CHANGELOG.md)。

> 当前项目处于开发阶段，尚未提供完整的身份认证与权限控制。