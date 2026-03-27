# HOTA-PDDS - 和泰生产数据显示系统

## 项目简介

和泰生产数据显示系统（Hetai Production Data Display System，简称 HOTA-PDDS）是一个面向制造业的生产数据管理系统，主要功能包括：

- 从 SAP 系统同步生产数据（报工、设备、库存）
- 报工数据的查看、筛选、导出
- 数据分析（产量趋势、效率分析、异常分析、对比分析、报工数据分析）
- 用户权限管理（基于角色的菜单权限控制）
- 数据同步管理（手动触发/自动定时同步）

## 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端 | React | 18.2 |
| 前端 UI | Ant Design | 5.12 |
| 前端图表 | ECharts | 5.4 |
| 前端状态 | Zustand | 4.4 |
| 前端构建 | Vite | 5.0 |
| 后端 | Django | 5.2 |
| 后端 API | Django REST Framework | 3.14 |
| 后端认证 | Simple JWT | 5.3 |
| 异步任务 | Celery | 5.3 |
| 定时任务 | Celery Beat | 5.3 |
| WebSocket | Django Channels | 4.0 |
| 数据库 | MySQL | 8.0+ |
| 缓存 | Redis | 7.0+ |
| SAP 对接 | pyrfc | 3.3.1 |

## 目录结构

```
HOTA-PDDS/
├── backend/                    # 后端项目
│   ├── config/                 # Django 配置
│   │   ├── settings/           # 多环境配置
│   │   │   ├── base.py         # 基础配置
│   │   │   ├── dev.py          # 开发环境
│   │   │   └── prod.py         # 生产环境
│   │   ├── urls.py             # 主路由
│   │   ├── celery.py           # Celery 配置
│   │   ├── wsgi.py             # WSGI 入口
│   │   └── asgi.py             # ASGI 入口
│   ├── apps/                   # 业务应用
│   │   ├── users/              # 用户权限模块
│   │   ├── basics/             # 基础数据模块
│   │   ├── report_work/        # 报工模块
│   │   ├── equipment/          # 设备模块
│   │   ├── inventory/          # 库存模块
│   │   ├── analysis/           # 数据分析模块
│   │   ├── sync/               # 同步管理模块
│   │   └── system/             # 系统管理模块（含management命令）
│   ├── tasks/                  # Celery 任务
│   ├── utils/                  # 工具函数
│   │   ├── sap_client.py       # SAP 客户端
│   │   ├── sync_utils.py       # 同步工具函数
│   │   ├── filters.py          # 过滤器
│   │   └── pagination.py       # 分页器
│   ├── manage.py               # Django 管理脚本
│   ├── requirements.txt        # Python 依赖
│   └── .env                    # 环境变量
│
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── components/         # 公共组件
│   │   │   └── Layout/         # 布局组件
│   │   ├── pages/              # 页面组件
│   │   │   ├── ReportWork/     # 报工页面
│   │   │   ├── Equipment/      # 设备页面
│   │   │   ├── Inventory/      # 库存页面
│   │   │   ├── Analysis/       # 分析页面
│   │   │   ├── Export/         # 导出页面
│   │   │   └── System/         # 系统管理页面
│   │   ├── services/           # API 服务
│   │   ├── utils/              # 工具函数（含usePagination Hook）
│   │   ├── App.jsx             # 应用入口
│   │   └── main.jsx            # 主入口
│   ├── package.json            # 前端依赖
│   └── vite.config.js          # Vite 配置
│
├── sap接口文档.md               # SAP RFC 接口文档
├── README.md                   # 本文档
├── AGENTS.md                   # AI/协作者指南
└── DEV_LOG.md                  # 开发日志
```

## 环境变量

在 `backend/` 目录下创建 `.env` 文件：

```env
# Django设置
DJANGO_SETTINGS_MODULE=config.settings.dev
DJANGO_SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# 数据库配置
DB_NAME=hetait_production
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306

# Redis配置（无密码时直接使用 localhost）
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# SAP配置
SAP_CLIENT_TYPE=rfc          # mock 或 rfc
SAP_HOST=192.168.xxx.xxx
SAP_CLIENT=100
SAP_USER=your-sap-user
SAP_PASSWORD=your-sap-password
```

## 快速开始

### 1. 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
# 编辑 .env 文件

# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建初始数据（角色、管理员账号）
python manage.py shell < management/commands/init_data.py

# 一键启动（推荐，包含 Django + Celery Worker + Celery Beat）
python manage.py start_all

# 或分别启动
python manage.py runserver
celery -A config worker -l info -P solo    # Windows需要 -P solo
celery -A config beat -l info
```

### 2. 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 3. 访问系统

- 前端：http://localhost:3000
- 后端 API：http://localhost:8000/api/v1/
- 管理后台：http://localhost:8000/admin/

默认管理员账号：admin / admin123

## 部署说明

### 生产环境服务

| 服务 | 用途 |
|------|------|
| Nginx | 反向代理、静态文件服务、HTTPS |
| Gunicorn | WSGI 服务器（替代 Django runserver） |
| Supervisor | 进程管理（Gunicorn、Celery Worker、Celery Beat） |
| Redis | 缓存、Celery Broker |
| MySQL | 数据库 |

### 部署步骤简述

1. **Nginx 配置**：配置反向代理到 Gunicorn，前端构建后由 Nginx 提供静态文件
2. **Gunicorn 启动**：
   ```bash
   gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
   ```
3. **Supervisor 配置**：管理 Gunicorn、Celery Worker、Celery Beat 进程，确保自动重启
4. **前端构建**：
   ```bash
   cd frontend
   npm run build
   ```

## API 文档

所有 API 接口统一前缀：`/api/v1/`

| 模块 | 路径 | 说明 |
|------|------|------|
| 认证 | `/api/v1/auth/` | 登录、刷新Token、用户信息 |
| 报工 | `/api/v1/report-work/` | 报工数据 CRUD、统计、分析、导出 |
| 分析 | `/api/v1/analysis/` | 产量、效率、异常、对比分析 |
| 同步 | `/api/v1/sync/` | 数据同步触发、状态、日志 |
| 系统 | `/api/v1/system/` | 用户、角色、配置、任务管理 |

## License

内部项目，未经授权不得外传。
