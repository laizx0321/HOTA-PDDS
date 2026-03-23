# AGENTS.md - AI/协作者指南

## 项目当前状态

**阶段：第一期完成**

已完成：
- [x] 后端项目初始化 (Django + DRF + Celery + Channels)
- [x] 多环境配置 (base/dev/prod)
- [x] 数据库模型创建 (14张表)
- [x] 初始数据脚本 (角色/管理员/系统配置)
- [x] 前端项目初始化 (React + Ant Design + Vite)
- [x] 路由配置与基础布局
- [x] API请求封装 (Axios + JWT拦截器)
- [x] 前后端联调验证 (健康检查接口)

未完成：
- [ ] SAP对接 (PyRFC)
- [ ] 数据同步任务实现
- [ ] 业务接口实现
- [ ] WebSocket实时推送

## 技术栈版本

| 组件 | 版本 |
|------|------|
| Python | 3.13 |
| Django | 5.2 |
| DRF | 3.14 |
| Celery | 5.3 |
| Channels | 4.3 |
| PyMySQL | 1.1 |
| React | 18.2 |
| Ant Design | 5.12 |
| ECharts | 5.4 |
| Zustand | 4.4 |
| Vite | 5.0 |

## 代码规范与约定

### 目录结构
- 后端配置在 `config/` 目录，非项目名目录
- 业务模块在 `apps/` 下，每个模块包含 `models.py / views.py / serializers.py / urls.py / apps.py`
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

## 已实现的核心模块

### 后端应用 (apps/)

| 应用 | 数据库表 | 说明 |
|------|----------|------|
| users | sys_user, sys_role, sys_log, sys_config, sys_task | 用户认证与权限 |
| basics | basics_workshop, basics_production_line, basics_team, basics_device, basics_material, basics_warehouse | 基础数据 |
| report_work | prod_report_work | 报工数据 |
| equipment | prod_equipment | 设备数据 |
| inventory | prod_inventory | 库存数据 |
| analysis | prod_daily_summary | 每日汇总 |

### 前端页面 (pages/)

- Dashboard - 生产总览 (含健康检查展示)
- ReportWork - 报工列表
- Equipment - 设备状态
- Inventory - 库存列表
- Analysis - 产量/效率/异常/对比分析
- System - 用户/角色/配置/任务/日志管理

### 已实现接口

唯一已实现的业务接口：
```
GET /api/v1/health/  # 健康检查，无需认证
```

## 已知问题与注意事项

1. **SAP对接未开始** - PyRFC 依赖 SAP NW RFC SDK，需要单独安装
2. **数据同步任务未实现** - `tasks/sync_sap.py` 和 `tasks/data_clean.py` 只有骨架
3. **业务接口未实现** - 所有 `views.py` 为空，需要逐模块开发
4. **序列化器未创建** - `serializers.py` 文件未创建
5. **权限控制未集成** - 虽然定义了角色和权限模型，但未在接口中应用
6. **WebSocket未实现** - `websocket_urls.py` 路由为空

## 数据库连接

```
主机: localhost
端口: 3306
数据库: hetait_production
用户: root
密码: Jaqmua6n@163
```

## 下一步计划

按 `系统规划方案/07_开发实施计划.md`，第二期开发报工模块：

1. 创建 `report_work` 应用的 Model、Serializer、View
2. 实现报工数据 CRUD 接口
3. 实现报工统计接口
4. 创建 Celery 同步任务骨架
5. 前端报工列表页面对接真实接口
