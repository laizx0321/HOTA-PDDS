# AGENTS.md - AI/协作者指南

## 项目当前状态

**阶段：第二期进行中 - SAP真实接口对接完成**

### 已完成

- [x] 后端项目初始化 (Django + DRF + Celery + Channels)
- [x] 多环境配置 (base/dev/prod)
- [x] 数据库模型创建 (15张表，含 sys_sync_log)
- [x] 初始数据脚本 (角色/管理员/系统配置)
- [x] 前端项目初始化 (React + Ant Design + Vite)
- [x] 路由配置与基础布局
- [x] API请求封装 (Axios + JWT拦截器)
- [x] 前后端联调验证 (健康检查接口)
- [x] 报工模块 CRUD 接口 (serializer/view/urls)
- [x] 报工统计接口 (按日期/产线/产品)
- [x] 报工数据导出 (Excel)
- [x] 前端报工列表页对接真实 API
- [x] SAP 客户端抽象层 (`utils/sap_client.py`)
- [x] SAP Mock 客户端 (开发用)
- [x] SAP RFC 客户端 (`RFC_READ_TABLE` 真实接口)
- [x] 数据同步管理模块 (`apps/sync/` - 模型/序列化器/视图/路由)
- [x] Celery 同步任务 (`tasks/sync_sap.py` - 已接入 SAP 客户端)
- [x] 前端同步管理页面 (`System/SyncManager.jsx`)
- [x] pyrfc 安装 (Python 3.12 + SAP NW RFC SDK)

### 未完成

- [ ] 设备模块 (views/serializers/urls 为空)
- [ ] 库存模块 (views/serializers/urls 为空)
- [x] 分析模块 (后端4个接口 + 前端4个页面对接完成)
- [x] 用户/角色/权限管理后端接口 (用户CRUD + 角色CRUD + 用户信息接口)
- [ ] 系统配置/定时任务/操作日志后端接口
- [ ] WebSocket实时推送

## 技术栈版本

| 组件 | 版本 |
|------|------|
| Python | 3.12.10 |
| Django | 5.2 |
| DRF | 3.14 |
| Celery | 5.3 |
| Channels | 4.0 |
| PyMySQL | 1.1 |
| pyrfc | 3.3.1 (GitHub wheel) |
| React | 18.2 |
| Ant Design | 5.12 |
| ECharts | 5.4 |
| Zustand | 4.4 |
| Vite | 5.0 |

## 代码规范与约定

### 目录结构

- 后端配置在 `config/` 目录，非项目名目录
- 业务模块在 `apps/` 下，每个模块包含 `models.py / views.py / serializers.py / urls.py / apps.py`
- Celery 任务在 `tasks/` 目录
- 工具函数在 `utils/` 目录
- 前端页面在 `src/pages/` 下，按功能模块分目录

### 命名规范

- 数据库表名：`sys_` (系统表)、`basics_` (基础数据)、`prod_` (生产数据)
- API路径：统一 `/api/v1/` 前缀
- 权限标识：`模块:操作` 或 `模块:子模块:操作`，如 `report_work:read`
- Django模型类：PascalCase，如 `ReportWork`
- 数据库字段：snake_case，如 `order_no`

### API设计风格

- RESTful 规范
- 列表接口支持 `page`、`page_size` 分页
- 筛选参数使用查询字符串
- 响应格式统一：
  ```json
  {
    "code": 200,
    "message": "success",
    "data": {}
  }
  ```

### 错误处理

- 后端使用 DRF 异常处理
- 前端 Axios 拦截器统一处理 401/500 错误
- JWT Token 过期自动刷新

### SAP 客户端约定

- 通过 `settings.SAP_CLIENT_TYPE` 切换 `mock` / `rfc`
- 工厂函数 `get_sap_client()` 返回客户端实例
- Mock 客户端与 RFC 客户端返回**统一字段结构**，切换无感
- `RFC_READ_TABLE` 封装：`_rfc_read_table()`（单次）/ `_rfc_read_table_paged()`（自动分页）
- 同步操作幂等：使用 `update_or_create`，唯一键组合见各 save 函数
- SAP 接口文档：`D:\111\sap接口文档.md`

### SAP 数据关联规则

```
AFRU (报工确认) ──AUFNR──→ AFKO (订单头) ──AUFPL──→ AFVC (工序)
                     └──PLNBEZ──→ MAKT (物料描述, SPRAS=1)
```

工厂代码：1100、2100、2200

## 已实现的核心模块

### 后端应用 (apps/)

| 应用 | 数据库表 | 说明 | 状态 |
|------|----------|------|------|
| users | sys_user, sys_role, sys_log, sys_config, sys_task | 用户认证与权限 | 模型完成，接口待开发 |
| basics | basics_workshop, basics_production_line, basics_team, basics_device, basics_material, basics_warehouse | 基础数据 | 模型完成，接口待开发 |
| report_work | prod_report_work | 报工数据 | **已完成** CRUD + 统计 + 导出 |
| sync | sys_sync_log | 同步日志 | **已完成** 触发/状态/日志/配置 |
| equipment | prod_equipment | 设备数据 | 模型完成，接口待开发 |
| inventory | prod_inventory | 库存数据 | 模型完成，接口待开发 |
| analysis | prod_daily_summary | 每日汇总 | 模型完成，接口待开发 |
| system | - | 系统管理 | 仅健康检查接口 |

### 工具函数 (utils/)

| 文件 | 说明 | 状态 |
|------|------|------|
| pagination.py | 自定义分页器 (StandardResultsSetPagination) | 已完成 |
| filters.py | 过滤器 (ReportWorkFilter/EquipmentFilter/InventoryFilter) | 已完成 |
| export.py | Excel导出 (openpyxl) | 已完成 |
| cache.py | 缓存工具 | 骨架 |
| sap_client.py | SAP客户端抽象层 (SAPMockClient/SAPRFCClient) | **已完成** |

### Celery 任务 (tasks/)

| 文件 | 任务 | 说明 | 状态 |
|------|------|------|------|
| sync_sap.py | sync_report_work | 同步报工数据 | 已接入 SAP 客户端 |
| sync_sap.py | sync_equipment | 同步设备数据 | 已接入 SAP 客户端（RFC返回空） |
| sync_sap.py | sync_inventory | 同步库存数据 | 已接入 SAP 客户端（RFC返回空） |
| data_clean.py | - | 数据清洗 | 骨架 |

### 前端页面 (pages/)

| 页面 | 路由 | 说明 | 状态 |
|------|------|------|------|
| Dashboard | /dashboard | 生产总览 | 含健康检查，图表为静态占位 |
| ReportWorkList | /report-work/list | 报工列表 | **已完成** 对接真实 API |
| EquipmentStatus | /equipment/status | 设备状态 | 静态占位 |
| InventoryList | /inventory/list | 库存列表 | 静态占位 |
| Analysis (4个) | /analysis/* | 数据分析 | 静态占位 |
| System (5个) | /system/* | 系统管理 | 静态占位 |
| SyncManager | /system/sync | 同步管理 | **已完成** 对接真实 API |

## 已知问题与注意事项

1. **requirements.txt 中 Django 版本写的是 4.2** — 但实际代码使用了 Django 5.2 的特性，需修正
2. **业务接口大部分为空** — equipment/inventory/analysis/views.py 均为空文件
3. **权限控制未集成** — 虽然定义了角色和权限模型，但未在接口中应用
4. **WebSocket 未实现** — `websocket_urls.py` 路由为空
5. **基础数据模块接口未开发** — basics/views.py 为空
6. **报工数据部分字段暂不获取** — line_code(产线)、duration(工时)、operator(操作员) 在 RFC 中暂不获取

## 数据库连接

```
主机: localhost
端口: 3306
数据库: hetait_production
用户: root
密码: Jaqmua6n@163
```

## 下一步计划

按 `系统规划方案/07_开发实施计划.md`，后续开发顺序：

1. **设备模块** — serializer/view/urls + 前端设备状态页
2. **库存模块** — serializer/view/urls + 前端库存列表页
3. **分析模块** — 产量/效率/异常分析接口
4. **系统管理接口** — 用户/角色/配置/任务/日志
5. **WebSocket 实时推送**
