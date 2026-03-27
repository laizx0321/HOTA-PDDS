# AGENTS.md - AI/协作者指南

## 项目当前状态

**阶段：第二期进行中 - SAP对接完成，增量同步优化完成，报工数据分析完成**

### 已完成

- [x] 后端项目初始化 (Django + DRF + Celery + Channels)
- [x] 多环境配置 (base/dev/prod)
- [x] 数据库模型创建 (15张表)
- [x] 初始数据脚本 (角色/管理员/系统配置)
- [x] 前端项目初始化 (React + Ant Design + Vite)
- [x] 路由配置与基础布局（含侧边栏固定）
- [x] API请求封装 (Axios + JWT拦截器)
- [x] 报工模块 CRUD 接口
- [x] 报工统计接口 (按日期/产线/产品)
- [x] 报工数据导出 (Excel)
- [x] SAP 客户端抽象层 (`utils/sap_client.py`)
- [x] SAP Mock 客户端 (开发用)
- [x] SAP RFC 客户端 (`RFC_READ_TABLE` 真实接口)
- [x] 数据同步管理模块 (`apps/sync/`)
- [x] Celery 同步任务 (`tasks/sync_sap.py`)
- [x] Celery Beat 定时同步（每3分钟）
- [x] 增量同步优化（基于 ERZET 时间过滤）
- [x] SAP 批量查询优化（IN 条件，每批3个）
- [x] 数据分析模块 (产量/效率/异常/对比分析)
- [x] 报工数据分析页面（9种图表）
- [x] 用户/角色权限管理 (JWT认证 + RBAC权限)
- [x] 前端权限菜单动态显示
- [x] 前端登录流程修复 (token验证、用户信息获取)
- [x] 通用分页 Hook (`usePagination`)
- [x] 一键启动命令 (`manage.py start_all`)

### 未完成

- [ ] 设备模块 (views/serializers/urls 为空)
- [ ] 库存模块 (views/serializers/urls 为空)
- [ ] 系统配置/定时任务/操作日志后端接口
- [ ] WebSocket实时推送

## 技术栈版本

| 组件 | 版本 |
|------|------|
| Python | 3.12 |
| Django | 5.2 |
| DRF | 3.14 |
| Celery | 5.3 |
| Channels | 4.0 |
| PyMySQL | 1.1 |
| pyrfc | 3.3.1 |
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
- 前端通用 Hook 在 `src/utils/` 目录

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
- 同步操作幂等：使用 `update_or_create`
- SAP 接口文档：`sap接口文档.md`

### SAP RFC_READ_TABLE 重要约定

**1. 字段解析方式**

RFC_READ_TABLE 返回的数据需使用 FIELDS 元数据中的 OFFSET 和 LENGTH 解析，而非简单的分隔符分割。

```python
returned_fields = result.get('FIELDS', [])
for item in result.get('DATA', []):
    wa = item['WA']
    row = {}
    for field_meta in returned_fields:
        field_name = field_meta['FIELDNAME']
        offset = int(field_meta['OFFSET'])
        length = int(field_meta['LENGTH'])
        row[field_name] = wa[offset:offset+length].strip()
```

**2. 数量字段转换**

SAP 返回的数量字段（如 LMNGA、XMNGA、GAMNG）是浮点数格式字符串：
```python
actual_qty = int(float(sap_data.get('LMNGA', 0) or 0))
```

**3. OPTIONS 条件限制**

- AFRU 表：日期条件必须用 **AND 写法**（单行），不支持多行条件
  ```python
  # 正确
  afru_options = [f"WERKS = '{werks}' AND BUDAT >= '{date_from}' AND BUDAT <= '{date_to}'"]
  # 错误（会报 OPTION_NOT_VALID）
  afru_options = [f"WERKS = '{werks}'", f"BUDAT >= '{date_from}'"]
  ```

- AFKO/AFVC 表：IN 条件最多支持 **3 个值**
  ```python
  # 正确（每批3个）
  afko_options = [f"AUFNR IN ('001', '002', '003')"]
  # 错误（超过3个会报 OPTION_NOT_VALID）
  afko_options = [f"AUFNR IN ('001', '002', '003', '004')"]
  ```

- MAKT 表：IN 条件支持更多值（测试50个正常）

**4. 增量同步机制**

- 基于 ERZET（时间）字段进行增量过滤
- SAP 的 ERZET 是北京时间，本地存储的 start_time 是 UTC 时间
- 比较时需要将本地时间转换为北京时间后再格式化为 ERZET
- 详见 `utils/sync_utils.py` 的 `calc_report_work_sync_range()` 函数

## 已实现的核心模块

### 后端应用 (apps/)

| 应用 | 功能 | 状态 |
|------|------|------|
| users | 用户/角色/权限管理 | ✅ 完成 |
| basics | 基础数据（车间/产线/仓库） | ⏳ 占位 |
| report_work | 报工数据管理 + 数据分析 | ✅ 完成 |
| equipment | 设备管理 | ⏳ 占位 |
| inventory | 库存管理 | ⏳ 占位 |
| analysis | 数据分析 | ✅ 完成 |
| sync | 数据同步管理 | ✅ 完成 |
| system | 系统管理 + 一键启动命令 | ✅ 部分完成 |

### 数据库模型 (models)

| 模型 | 表名 | 功能 |
|------|------|------|
| User | sys_user | 用户表 |
| Role | sys_role | 角色表 |
| OperationLog | sys_log | 操作日志表 |
| SystemConfig | sys_config | 系统配置表 |
| ScheduledTask | sys_task | 定时任务表 |
| SyncLog | sys_sync_log | 同步日志表 |
| ReportWork | prod_report_work | 报工数据表 |

### 主要接口

#### 认证接口 (`/api/v1/auth/`)
- `POST /login/` - 登录
- `POST /refresh/` - 刷新Token
- `GET /userinfo/` - 获取当前用户信息
- `POST /password/` - 修改密码

#### 报工接口 (`/api/v1/report-work/`)
- `GET /` - 报工列表（分页、筛选）
- `GET /<id>/` - 报工详情
- `GET /statistics/` - 报工统计
- `GET /analysis/` - 报工数据分析（图表数据）
- `GET /export/` - 导出Excel

#### 分析接口 (`/api/v1/analysis/`)
- `GET /output/` - 产量分析
- `GET /efficiency/` - 效率分析
- `GET /exception/` - 异常分析
- `GET /compare/` - 对比分析

#### 同步接口 (`/api/v1/sync/`)
- `POST /report-work/` - 触发报工同步
- `GET /status/` - 获取同步状态
- `GET /logs/` - 获取同步日志

#### 系统管理接口 (`/api/v1/system/`)
- `GET /users/` - 用户列表
- `POST /users/create/` - 创建用户
- `GET /roles/` - 角色列表
- `POST /roles/create/` - 创建角色

## 已知问题与注意事项

1. **Windows Celery**：必须使用 `-P solo` 参数，否则多进程会报错
2. **设备/库存模块**：RFC接口暂未实现（SAP未提供对应表），当前返回空列表
3. **Redis配置**：无密码时直接使用 `redis://localhost:6379/0`，不要写 `redis://:password@localhost:6379/0`
4. **前端登录**：每次登录会清除旧token，确保账号安全

## 下一步计划

按优先级排序：

1. **设备模块**：实现 `apps/equipment/` 的 serializer/view/urls，对接前端设备状态页
2. **库存模块**：实现 `apps/inventory/` 的 serializer/view/urls，对接前端库存列表页
3. **系统管理完善**：系统配置、定时任务、操作日志后端接口
4. **WebSocket**：实现生产数据实时推送

## 开发注意事项

1. 新增模块时，先在 `apps/` 下创建目录，包含 `__init__.py`、`apps.py`、`models.py`、`views.py`、`serializers.py`、`urls.py`
2. 在 `config/settings/base.py` 的 `INSTALLED_APPS` 中注册新应用
3. 在 `config/urls.py` 中添加路由
4. 前端在 `src/services/api.js` 中添加接口定义
5. 前端页面在 `src/pages/` 下创建目录和组件
6. 使用 `wrap_response()` 函数统一响应格式
7. 前端分页使用 `usePagination` Hook（`src/utils/usePagination.js`）
8. Django Filter 使用 `filterset_class` 而非 `filter_class`
9. 后端需要添加 `DjangoFilterBackend` 到 `filter_backends`
