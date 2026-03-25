# 开发日志

---

## 2026-03-24（上午）

### 任务：第二期报工模块开发 + SAP同步层搭建

**做了什么：**

#### 1. 报工模块后端

- 创建 `apps/report_work/serializers.py`
  - `ReportWorkSerializer` — 列表/详情展示（含 completion_rate、defect_rate 计算字段）
  - `ReportWorkCreateSerializer` — 创建/更新
  - `ReportWorkStatisticsSerializer` — 按日期统计
  - `ReportWorkStatisticsByLineSerializer` — 按产线统计
  - `ReportWorkStatisticsByProductSerializer` — 按产品统计

- 创建 `apps/report_work/views.py`
  - `ReportWorkViewSet` — 基于 DRF ModelViewSet
  - CRUD：list / retrieve / create / update / destroy
  - 统计：`statistics/`（按日期聚合）、`statistics/by-line/`（按产线）、`statistics/by-product/`（按产品）
  - 导出：`export/`（Excel，使用 openpyxl）
  - 过滤：`ReportWorkFilter`（start_date/end_date/workshop/line_code/product_code/order_no）
  - 分页：`StandardResultsSetPagination`（20条/页，最大1000）

- 配置 `apps/report_work/urls.py` — DRF Router 注册
- 修复 `utils/filters.py` — ReportWorkFilter model 绑定

#### 2. 前端报工列表页

- 重写 `pages/ReportWork/ReportWorkList.jsx`
  - 对接 `reportWorkApi`（列表/导出）
  - 筛选：日期范围、车间、产线、工单号
  - 表格列：工单号、产品名称、工序、车间、产线、计划量、实际量、完成率、不良率、操作员、报工日期
  - 分页、导出 Excel

#### 3. SAP 客户端抽象层

- 创建 `utils/sap_client.py`
  - `SAPClientInterface` — 抽象基类（connect/disconnect/test_connection/fetch_report_work/fetch_equipment/fetch_inventory）
  - `SAPMockClient` — Mock 实现，生成随机模拟数据（车间A/B/C、5条产线、3种产品、4道工序）
  - `SAPRFCClient` — RFC 实现，方法体为 NotImplementedError（待真实接口文档）
  - `get_sap_client()` — 工厂函数，根据 `settings.SAP_CLIENT_TYPE` 返回对应客户端

- 在 `config/settings/base.py` 添加 SAP 配置项
  - `SAP_CLIENT_TYPE` (mock | rfc)
  - `SAP_HOST / SAP_CLIENT / SAP_USER / SAP_PASSWORD`

#### 4. 数据同步管理模块

- 创建 `apps/sync/` 目录及完整模块：
  - `models.py` — `SyncLog` 模型（sys_sync_log 表，记录 task_name/status/total_count/success_count/fail_count/duration/error_msg/date_from/date_to/created_at）
  - `serializers.py` — SyncLogSerializer / SyncTriggerSerializer / SyncConfigSerializer / SyncStatusSerializer
  - `views.py` — 手动触发同步（POST）、查询状态（GET）、日志列表（GET，分页+筛选）、配置管理（GET/PUT）
  - `urls.py` — 6个路由
  - `apps.py` — 应用配置
  - `migrations/0001_initial.py` — 数据库迁移

- 核心逻辑：`_do_sync()` 通用同步函数
  - 调用 SAP 客户端拉取数据
  - 字段映射（SAP字段 → 本地字段）
  - 幂等写入（update_or_create，按唯一键去重）
  - 记录 SyncLog

- `_save_report_work` — 报工数据保存（唯一键：order_no + process_code + report_date）
- `_save_equipment` — 设备数据保存（唯一键：device_code + record_date）
- `_save_inventory` — 库存数据保存（唯一键：material_code + warehouse + record_date）

#### 5. Celery 同步任务改造

- 重写 `tasks/sync_sap.py`
  - 3个任务：`sync_report_work` / `sync_equipment` / `sync_inventory`
  - 接入 SAP 客户端（`get_sap_client()`）
  - 通用同步逻辑 `_do_sync_task()`
  - 数据保存函数与 views.py 中共享

#### 6. 前端同步管理页面

- 创建 `pages/System/SyncManager.jsx`
  - 3个同步状态卡片（报工/设备/库存）：最后同步时间、状态、数据量、耗时
  - "立即同步"按钮（调用 syncApi）
  - 同步日志表格：任务、状态、数据量、成功/失败、耗时、错误信息
  - 日志筛选：按任务名、状态、日期范围

- 更新 `App.jsx` — 添加 `/system/sync` 路由
- 更新 `BasicLayout.jsx` — 添加"数据同步"菜单项
- 更新 `services/api.js` — 添加 `syncApi`（7个接口）

#### 7. 基础设施补全

- 在 `apps/users/models.py` 添加 `SystemConfig.get_value()` / `set_value()` 类方法
- 注册 `apps.sync` 到 `INSTALLED_APPS`
- 注册 `/api/v1/sync/` 到 `config/urls.py`
- 创建数据库迁移并执行

#### 8. pyrfc 安装

- Python 从 3.13 降级到 3.12.10（pyrfc 兼容性）
- 从 GitHub Releases 下载预编译 wheel：`pyrfc-3.3.1-cp312-cp312-win_amd64.whl`
- 设置 `SAPNWRFC_HOME` 环境变量指向 `D:\111\win-nwrfc750P_6-70002755\nwrfcsdk`
- 安装 pyrfc 到 Python 3.12

#### 9. 规划文档更新

- `系统规划方案/05_后端规划.md` — 新增同步模块 API + SAP 连接层设计 + 目录结构更新
- `系统规划方案/07_开发实施计划.md` — 第2周调整为"报工模块 + SAP同步层"

#### 10. 验证

- `python manage.py check` 通过
- `python manage.py migrate sync` 成功
- `vite build` 构建成功

**为什么这么做：**

- SAP 客户端采用适配器模式：开发阶段用 Mock 生成数据，后续切换 RFC 无感
- 同步模块独立于系统管理（`/api/v1/sync/` 而非 `/api/v1/system/`）：职责清晰，后续可独立扩展
- 通用 `_do_sync()` 函数：3个同步任务共享逻辑，减少重复代码
- pyrfc 使用预编译 wheel：避免从源码编译的环境问题
- SyncLog 表独立记录：方便排查同步问题，不污染操作日志

**遇到的坑及解决方案：**

1. **pyrfc PyPI 版本全部撤回**
   - 问题：`pip install pyrfc` 提示 "No matching distribution found"
   - 解决：从 GitHub Releases (v3.3.1) 下载预编译 wheel 安装
   - 教训：pyrfc 的 PyPI 发布不稳定，优先使用 GitHub Releases

2. **SAPNWRFC_HOME 环境变量未传递**
   - 问题：`set SAPNWRFC_HOME=... && pip install ...` 中 pip 子进程看不到变量
   - 解决：先用 `setx` 永久设置，再用 `set` 设置当前会话
   - 教训：Windows 环境变量在 cmd && 链中不传递给子进程，需分开执行

3. **SyncConfigSerializer 中 IntegerField 误用 max_length**
   - 问题：`IntegerField(max_length=3600)` 报 TypeError
   - 解决：改为 `IntegerField(max_value=3600)`
   - 教训：IntegerField 用 max_value，CharField 用 max_length

**下一步建议：**

SAP 接口文档已修改完成，SAPRFCClient 已实现。继续开发：
1. 设备模块 — serializer/view/urls + 前端设备状态页
2. 库存模块 — serializer/view/urls + 前端库存列表页

---

## 2026-03-24（下午）

### 任务：SAP 真实 RFC 接口对接

**做了什么：**

1. 实现 `SAPRFCClient` 完整功能 (`utils/sap_client.py`)
   - `_rfc_read_table(table, fields, options, row_count)` — 通用 RFC_READ_TABLE 调用 + WA 字符串解析
   - `_rfc_read_table_paged(table, fields, options)` — 自动分页（超过5000行循环读取）
   - `fetch_report_work(date_from, date_to)` — 四表关联查询流程：
     1. AFRU 按 BUDAT + WERKS(1100/2100/2200) 筛选
     2. 收集 AUFNR → 批量查 AFKO → 取 PLNBEZ、GAMNG、AUFPL
     3. 收集 AUFPL → 批量查 AFVC → 取 LTXA1（工序描述）
     4. 收集 PLNBEZ → 批量查 MAKT(SPRAS=1) → 取 MAKTX
     5. 组装返回本地字段结构
   - `fetch_equipment()` / `fetch_inventory()` — 暂返回空列表（文档中无对应表）

2. 统一 Mock/RFC 客户端字段结构
   - Mock 客户端字段名改为与 RFC 一致：`LMNGA`(实际量)、`XMNGA`(报废量)、`ERZET`(确认时间)
   - 两个客户端返回相同结构，切换无感

3. 适配 `_save_report_work()` 新字段名
   - `apps/sync/views.py` 和 `tasks/sync_sap.py` 同步更新
   - `IGMNG` → `LMNGA`、`RMNGE` → `XMNGA`、`ISDZ` → `START_TIME`

4. 读取并确认 SAP 接口文档
   - 唯一接口：`RFC_READ_TABLE`
   - 数据表：AFRU(报工)、AFKO(订单头)、AFVC(工序)、MAKT(物料)
   - 筛选规范：报工必传 BUDAT + WERKS，分页限制 ≤5000 行

5. 验证
   - `python manage.py check` 通过（无警告）
   - `vite build` 构建成功

**为什么这么做：**

- 使用 `RFC_READ_TABLE` 而非自定义 BAPI：文档约束零 SAP 端修改，仅用原生接口
- 批量查询 + 字典缓存：避免 N+1 查询，先收集关键字段再一次性查关联表
- 分批拼接 OR 条件：RFC_READ_TABLE 不支持 IN 操作符，需要将 AUFNR 列表拆成 OR 条件
- Mock 客户端统一字段名：确保开发/生产环境切换时业务代码零修改

**遇到的坑及解决方案：**

暂无

**下一步建议：**

按实施计划继续开发：
1. 设备模块 — serializer/view/urls + 前端设备状态页
2. 库存模块 — serializer/view/urls + 前端库存列表页
3. 分析模块 — 产量/效率/异常分析接口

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
