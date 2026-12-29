# Estrella

Estrella 是一个基于 Django REST Framework 的前后端分离通用基础工程，
旨在为业务系统提供统一的用户认证、权限管理、日志管理等基础能力。

支持独立运行、独立维护，并通过 Git Upstream 机制为业务项目提供持续更新。

## 项目状态

项目初始化阶段，开发中。

## 功能规划

- [ ] 用户管理
- [ ] 身份认证
- [ ] RBAC 权限管理
- [ ] 日志管理
- [ ] 公共基础组件
- [ ] 业务模块扩展
- [ ] 前端管理系统

## 技术栈

### 后端

- Python
- Django
- Django REST Framework
- MySQL

### 前端

待确定。

## 目录结构

```text
Estrella/
├── backend/        # 后端工程
├── frontend/       # 前端工程
├── docs/           # 项目文档
├── .gitignore      # Git 忽略规则
└── README.md       # 项目说明
```

## 设计原则

- 基础功能与业务功能分离
- 基础工程独立开发与维护
- 业务模块通过预留机制进行扩展
- 减少业务项目对基础源码的修改
- 支持基础工程的持续升级