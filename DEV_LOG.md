# 开发日志

---

## 2026-03-23

### 任务：完成第一期基础框架搭建

**做了什么：**

1. 后端项目初始化
   - 使用 Django 创建项目，配置目录结构为 `config/`
   - 配置多环境 settings (base/dev/prod)
   - 安装依赖：Django, DRF, Celery, Channels, PyMySQL, Redis, openpyxl 等
   - 配置 Celery + Redis 作为消息队列和结果存储
   - 配置 Django Channels 支持 WebSocket

2. 数据库模型创建
   - 用户权限模块：sys_user, sys_role, sys_log, sys_config, sys_task (5张表)
   - 基础数据模块：basics_workshop, basics_production_line, basics_team, basics_device, basics_material, basics_warehouse (6张表)
   - 生产数据模块：prod_report_work, prod_equipment, prod_inventory, prod_daily_summary (4张表)
   - 自定义 User 模型，支持 JWT 认证

3. 初始数据脚本
   - 创建 `init_data` 管理命令
   - 初始化3个角色：系统管理员、生产主管、普通用户
   - 创建管理员账号 admin/admin123
   - 初始化系统配置：同步间隔、数据保留天数、告警开关等

4. 前端项目初始化
   - 使用 Vite + React 18 创建项目
   - 安装依赖：Ant Design 5, ECharts, Axios, Zustand
   - 配置路由结构（按 04_前端规划.md）
   - 创建基础布局组件 BasicLayout (Header/Sider/Content/Footer)
   - 封装 Axios 请求拦截器（JWT Token 自动刷新）
   - 定义所有 API 接口

5. 基础联调验证
   - 后端提供 `/api/v1/health/` 健康检查接口
   - 前端 Dashboard 页面调用并展示连接状态
   - 验证前后端通信正常

**为什么这么做：**

- 选择 Zustand 而非 Redux：轻量级，API 简洁，适合数据显示系统
- 选择 Vite 而非 Webpack：启动快，配置简单
- 选择 Django 原生 User 模型扩展：兼容 Django Admin 和权限系统
- 使用 PyMySQL 而非 mysqlclient：纯 Python 实现，安装简单
- 多环境配置：方便开发/生产环境切换

**遇到的坑及解决方案：**

1. **擅自更改数据库选型**
   - 问题：未经用户同意，将 MySQL 改为 SQLite
   - 解决：用户指出后立即修正，恢复 MySQL 配置
   - 教训：任何偏离规划的修改必须先询问用户

2. **manage.py 配置错误**
   - 问题：`DJANGO_SETTINGS_MODULE` 指向不存在的 `config.settings`
   - 解决：改为 `config.settings.dev`
   - 原因：创建项目时使用 `django-admin startproject config .`，默认配置是 `config.settings`，但后来将其拆分为 settings 目录

**下一步建议：**

按开发实施计划，开始第二期报工模块开发：
1. 实现 `report_work` 应用的序列化器
2. 实现报工数据 CRUD 接口
3. 实现报工统计接口
4. 前端报工列表页面对接真实接口
