# 和泰生产数据显示系统（HOTA-PDDS）

将 SAP 系统中的生产数据进行可视化展示，帮助生产主管、公司高层实时掌握生产状况，辅助决策分析。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + Ant Design 5 + ECharts 5 + Zustand + Vite |
| 后端 | Python 3.12 + Django 5.2 + DRF 3.14 + Celery 5.3 |
| 实时 | Django Channels 4.x + WebSocket |
| 数据库 | MySQL 8.0 + Redis 7 |
| SAP对接 | PyRFC 3.3.1（SAP NW RFC SDK） |
| 部署 | Nginx + Gunicorn + Supervisor |

## 目录结构

```
.
├── backend/                              # 后端项目
│   ├── manage.py                         # Django管理入口
│   ├── requirements.txt                  # Python依赖
│   ├── .env.example                      # 环境变量模板
│   ├── config/                           # 项目配置
│   │   ├── __init__.py                   # PyMySQL + Celery初始化
│   │   ├── celery.py                     # Celery配置
│   │   ├── asgi.py                       # ASGI配置(WebSocket)
│   │   ├── wsgi.py                       # WSGI配置
│   │   ├── urls.py                       # 主路由
│   │   └── settings/
│   │       ├── base.py                   # 基础配置
│   │       ├── dev.py                    # 开发环境
│   │       └── prod.py                   # 生产环境
│   ├── apps/                             # 业务模块
│   │   ├── users/                        # 用户认证与权限
│   │   ├── basics/                       # 基础数据(车间/产线/班组/设备/物料/仓库)
│   │   ├── report_work/                  # 报工管理 (已完成)
│   │   ├── equipment/                    # 设备管理
│   │   ├── inventory/                    # 库存管理
│   │   ├── analysis/                     # 数据分析
│   │   ├── sync/                         # 数据同步管理 (已完成)
│   │   └── system/                       # 系统管理(含健康检查)
│   ├── tasks/                            # Celery任务
│   │   ├── sync_sap.py                   # SAP数据同步 (已对接SAP客户端)
│   │   └── data_clean.py                 # 数据清洗
│   └── utils/                            # 工具函数
│       ├── pagination.py                 # 分页器
│       ├── filters.py                    # 过滤器
│       ├── export.py                     # 导出工具
│       ├── cache.py                      # 缓存工具
│       └── sap_client.py                 # SAP客户端 (Mock + RFC)
│
├── frontend/                             # 前端项目
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx                      # 入口文件
│       ├── App.jsx                       # 路由配置
│       ├── index.css                     # 全局样式
│       ├── components/
│       │   └── Layout/
│       │       └── BasicLayout.jsx       # 主布局(侧边栏+顶栏)
│       ├── pages/
│       │   ├── Login.jsx                 # 登录页
│       │   ├── Dashboard/                # 生产总览
│       │   ├── ReportWork/               # 报工管理 (已对接API)
│       │   ├── Equipment/                # 设备管理
│       │   ├── Inventory/                # 库存管理
│       │   ├── Analysis/                 # 数据分析
│       │   ├── Export.jsx                # 数据导出
│       │   └── System/                   # 系统管理
│       │       ├── UserManagement.jsx
│       │       ├── RoleManagement.jsx
│       │       ├── SystemConfig.jsx
│       │       ├── TaskManagement.jsx
│       │       ├── OperationLogs.jsx
│       │       └── SyncManager.jsx       # 同步管理 (已对接API)
│       ├── services/
│       │   ├── request.js                # Axios封装(JWT自动刷新)
│       │   └── api.js                    # API接口定义
│       └── store/
│           └── userStore.js              # 用户状态(Zustand)
│
├── 系统规划方案/                          # 设计文档
├── sap接口文档.md                        # SAP RFC接口对接文档
├── AGENTS.md                             # AI/协作者指南
├── DEV_LOG.md                            # 开发日志
└── README.md                             # 本文件
```

## 环境变量

复制 `backend/.env.example` 为 `backend/.env`，按需修改：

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

# Redis配置
REDIS_URL=redis://:your-password@localhost:6379/0
CELERY_BROKER_URL=redis://:your-password@localhost:6379/1
CELERY_RESULT_BACKEND=redis://:your-password@localhost:6379/2

# SAP配置 (mock | rfc)
SAP_CLIENT_TYPE=mock
SAP_HOST=sap-server-ip
SAP_CLIENT=100
SAP_USER=sap_user
SAP_PASSWORD=sap_password
```

## 快速开始

### 环境要求

- Python 3.12
- Node.js 18+
- MySQL 8.0
- Redis 7
- SAP NW RFC SDK（如需对接真实 SAP，否则使用 mock 模式即可）

### 后端启动

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 创建MySQL数据库
mysql -u root -p -e "CREATE DATABASE hetait_production CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 执行数据库迁移
python manage.py migrate

# 初始化数据(角色、管理员、系统配置)
python manage.py init_data

# 启动开发服务器
python manage.py runserver 8000
```

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:3000

### 默认账号

- 用户名：`admin`
- 密码：`admin123`

### SAP 模式切换

开发阶段使用 Mock 客户端（默认），无需 SAP 环境。如需对接真实 SAP：

1. 安装 SAP NW RFC SDK（`D:\111\win-nwrfc750P_6-70002755\nwrfcsdk`）
2. 设置环境变量 `SAPNWRFC_HOME` 指向 SDK 根目录
3. 从 GitHub Releases 安装 pyrfc wheel（`pyrfc-3.3.1-cp312-cp312-win_amd64.whl`）
4. 设置环境变量 `SAP_CLIENT_TYPE=rfc`
5. 填写 SAP 连接参数（HOST/CLIENT/USER/PASSWORD）

## API 接口

健康检查（无需认证）：
```
GET /api/v1/health/
```

已实现的接口前缀：

| 前缀 | 模块 | 状态 |
|------|------|------|
| `/api/v1/auth/` | 认证 | 骨架 |
| `/api/v1/basics/` | 基础数据 | 骨架 |
| `/api/v1/report-work/` | 报工管理 | **已完成** (CRUD + 统计 + 导出) |
| `/api/v1/sync/` | 数据同步管理 | **已完成** (触发/状态/日志/配置) |
| `/api/v1/equipment/` | 设备管理 | 待开发 |
| `/api/v1/inventory/` | 库存管理 | 待开发 |
| `/api/v1/analysis/` | 数据分析 | 待开发 |
| `/api/v1/system/` | 系统管理 | 骨架 |

## 部署说明

生产环境部署需要以下服务：

| 服务 | 用途 |
|------|------|
| Nginx | 反向代理、静态资源、SSL终止 |
| Gunicorn | WSGI服务器，运行业务API |
| Daphne | ASGI服务器，运行WebSocket |
| Celery Worker | 异步任务处理 |
| Celery Beat | 定时任务调度 |
| Supervisor | 进程管理与守护 |

详细部署步骤参见 `系统规划方案/08_部署方案.md`。
