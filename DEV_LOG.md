# 开发日志 - HOTA-PDDS

---

## 2026-03-26

### 任务简述
报工数据增量同步优化、Celery Beat定时任务、前端修复、报工数据分析页面

### 做了什么

1. **报工数据增量同步优化**
   - 创建 `utils/sync_utils.py`，实现 `calc_report_work_sync_range()` 函数
   - 基于 ERZET（报工时间）字段进行增量过滤，只获取 SAP 新增数据
   - 修复时区问题：SAP ERZET 是北京时间，本地存储是 UTC，比较时需转换
   - 效果：每次同步从 300+ 条降低到 10 条以内

2. **SAP 批量查询优化**
   - 测试发现 AFKO/AFVC 表的 IN 条件最多支持 3 个值
   - 修改 `sap_client.py`，AFKO/AFVC 每批 3 个，MAKT 每批 50 个
   - 添加回退机制：IN 条件失败时自动回退到逐条查询

3. **Celery Beat 定时任务**
   - 配置 `CELERY_BEAT_SCHEDULE`，报工同步每 3 分钟执行
   - 创建 `tasks/__init__.py` 导入任务模块，解决任务发现失败问题
   - 创建 `config/celery.py` 显式导入任务模块
   - 创建一键启动命令 `manage.py start_all`（Django + Worker + Beat）

4. **前端修复**
   - 创建通用分页 Hook `usePagination`，解决分页 pageSize 不生效问题
   - 修复侧边栏随页面滚动问题：添加 `position: fixed`
   - 修复查询条件不生效问题：后端添加 `DjangoFilterBackend`

5. **报工数据分析页面**
   - 创建 `ReportWorkAnalysis.jsx`，包含 9 种图表：
     - 概览卡片（总报工数、计划量、实际量、完成率、不良数）
     - 产量趋势图（计划量/实际量/不良量）
     - 完成率趋势图
     - 车间产量对比（柱状图）
     - 车间完成率对比（颜色标识达标情况）
     - 不良率趋势图（5%警戒线）
     - 车间不良率对比（颜色标识风险等级）
     - 产品产量排名 Top 10（横向柱状图）
     - 产线效率雷达图
   - 后端添加 `/api/v1/report-work/analysis/` 接口
   - 添加路由 `/analysis/report-work` 和菜单项

6. **ReportWork 模型修复**
   - `line_code` 字段添加 `blank=True, null=True`，解决 SAP 数据为空时保存失败

### 为什么这么做

1. **增量同步**：SAP 每天新增数据有限（几十条），全量同步浪费资源且耗时长
2. **ERZET 过滤**：SAP 没有"创建时间"字段，只能用 BUDAT（日期）+ ERZET（时间）组合判断
3. **批量查询**：RFC_READ_TABLE 逐条查询效率低，551 个工单需要 551 次查询
4. **Celery Beat**：自动化同步，无需人工干预
5. **通用分页 Hook**：避免重复代码，统一管理分页逻辑

### 遇到的坑及解决方案

1. **Redis 连接失败：Client sent AUTH, but no password is set**
   - 原因：`.env` 文件中 Redis 配置包含密码 `redis://:123456@localhost:6379/0`，但 Redis 无密码
   - 解决：修改 `.env` 文件，去掉密码 `redis://localhost:6379/0`

2. **Celery 任务未执行：Unknown command: start_all**
   - 原因：`management/commands/` 目录放在项目根目录，Django 无法发现
   - 解决：移动到已注册的 app 目录下 `apps/system/management/commands/`

3. **Celery Worker 报错：not enough values to unpack**
   - 原因：Windows 上 Celery 默认使用 prefork 多进程，有兼容性问题
   - 解决：添加 `-P solo` 参数，使用单进程模式

4. **AFKO IN 条件报错：OPTION_NOT_VALID**
   - 原因：AFKO 表的 IN 条件最多支持 3 个值
   - 解决：每批 3 个工单，测试确认阈值

5. **增量同步数据量仍很大**
   - 原因：本地 ERZET 是 UTC 时间（05:24:14），SAP ERZET 是北京时间（13:24:14）
   - 解决：`sync_utils.py` 中将本地时间转换为北京时间后再比较

6. **line_code 为 null 保存失败**
   - 原因：`line_code` 字段定义时没有 `null=True`
   - 解决：添加 `blank=True, null=True` 并执行数据库迁移

### 下一步建议

1. **设备模块开发**：实现 `apps/equipment/` 的 serializer/view/urls，对接前端设备状态页
2. **库存模块开发**：实现 `apps/inventory/` 的 serializer/view/urls，对接前端库存列表页
3. **系统管理完善**：系统配置、定时任务、操作日志后端接口
4. **添加 .gitignore**：排除 node_modules、__pycache__、.env 等文件

---

## 2026-03-25

### 任务简述
SAP数据同步测试与修复、分析模块开发、用户权限管理开发、前端登录流程修复

### 做了什么

1. **SAP数据同步测试与修复**
   - 测试SAP连接和报工数据同步功能
   - 修复RFC_READ_TABLE字段解析问题：改用FIELDS元数据中的OFFSET和LENGTH解析
   - 修复数量字段（LMNGA、XMNGA、GAMNG）转换问题：使用`int(float(...))`处理
   - 修改MAKT表查询条件，去掉`SPRAS=1`，仅通过MATNR查询
   - 成功同步996条报工数据到数据库

2. **数据分析模块开发**
   - 后端实现4个分析接口：产量/效率/异常/对比分析
   - 前端4个分析页面对接真实API

3. **用户/角色权限管理开发**
   - 创建`apps/users/serializers.py`
   - 实现用户管理接口：CRUD + 重置密码
   - 实现角色管理接口：CRUD
   - 实现用户信息接口：获取当前用户信息和权限列表

4. **前端登录流程修复**
   - 修复Login.jsx：登录前清除旧token
   - 修复BasicLayout.jsx：验证token、获取用户信息、动态菜单显示

### 为什么这么做

1. **RFC_READ_TABLE解析**：SAP返回的数据是固定宽度格式，需要根据FIELDS元数据解析
2. **数量字段转换**：SAP的数值字段以浮点数格式字符串返回
3. **权限菜单动态显示**：不同角色用户应只看到有权限的菜单

### 遇到的坑及解决方案

1. **RFC_READ_TABLE返回字段错位**：使用FIELDS元数据中的OFFSET和LENGTH解析
2. **MAKT表查询报错`OPTION_NOT_VALID`**：去掉SPRAS条件
3. **用户编辑时表单验证失败**：在setFieldsValue中添加username字段
4. **登录后仍显示管理员账号**：添加fetchUserInfo函数

### 下一步建议

1. 报工数据增量同步优化
2. 前端分页和查询功能修复
3. 报工数据分析页面开发

---

## 2026-03-24

### 任务简述
SAP真实接口对接、同步管理模块开发

### 做了什么

1. **SAP RFC客户端开发**
   - 创建`utils/sap_client.py`，封装RFC_READ_TABLE调用
   - 实现Mock客户端和RFC客户端双模式
   - 支持自动分页获取大数据量

2. **同步管理模块**
   - 创建`apps/sync/`模块（models/serializers/views/urls）
   - 创建SyncLog模型记录同步日志
   - 实现手动触发同步、查看同步状态、查看日志接口

3. **Celery同步任务**
   - 创建`tasks/sync_sap.py`
   - 实现报工数据同步任务

4. **pyrfc安装**
   - 安装SAP NW RFC SDK
   - 安装pyrfc 3.3.1

### 为什么这么做

1. **双模式客户端**：开发时使用Mock数据，生产时使用真实SAP接口
2. **自动分页**：RFC_READ_TABLE单次最多返回5000条
3. **Celery异步**：数据同步可能耗时较长，使用Celery异步执行

### 遇到的坑及解决方案

1. **pyrfc安装困难**：从GitHub下载whl文件手动安装

### 下一步建议

1. 测试SAP数据同步功能
2. 开发数据分析模块

---

## 2026-03-23

### 任务简述
项目初始化、基础架构搭建

### 做了什么

1. **后端项目初始化**
   - Django项目创建（config/目录结构）
   - 多环境配置（base/dev/prod）

2. **数据库模型创建**
   - 用户权限模块：User、Role、OperationLog、SystemConfig、ScheduledTask
   - 生产数据模块：ReportWork
   - 同步管理模块：SyncLog

3. **前端项目初始化**
   - React + Vite项目创建
   - Ant Design UI库集成
   - 路由配置与基础布局

4. **初始数据脚本**
   - 创建默认角色（管理员、生产主管、普通用户）
   - 创建管理员账号（admin/admin123）

### 为什么这么做

1. **config目录结构**：避免与项目名冲突
2. **多环境配置**：开发和生产环境使用不同配置
3. **JWT认证**：无状态认证，适合前后端分离架构

### 遇到的坑及解决方案

暂无

### 下一步建议

1. 实现报工模块CRUD接口
2. 对接SAP真实接口

---

*日志格式说明：*
- *日期：开发日期*
- *任务简述：本次开发的主要内容*
- *做了什么：详细记录开发内容*
- *为什么这么做：简要说明技术决策*
- *遇到的坑及解决方案：记录踩坑和解决方案*
- *下一步建议：后续开发建议*
