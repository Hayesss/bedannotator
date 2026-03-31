# BED 注释 Web 工具设计文档（Pixi 版）

**日期：** 2026-03-30

**目标：** 构建一个面向本地或内网部署的 Web 工具。用户登录后可上传单个 `BED` 文件与单个 `GTF/GFF3` 文件，由服务器完成注释计算，并长期保留原始输入文件与结果文件，供后续查看和下载。整个项目的环境、开发命令、测试命令与构建命令统一由 `pixi` 管理。

---

## 一、总览

这是一个前后端分离的内部 Web 应用，首版采用以下技术方向：

- 根目录：`pixi.toml` 统一环境与任务调度
- 后端：`FastAPI + SQLite + 本地文件存储`
- 前端：`React + Vite`
- 后端项目定义：`backend/pyproject.toml`
- 前端项目定义：`frontend/package.json`

核心原则：

- 用最少必要结构完成需求
- 不引入当前不需要的基础设施
- 不做多余抽象
- 环境管理统一收口到 `pixi`

---

## 二、范围

### 2.1 首版要做什么

- 用户名密码登录
- 用户之间的任务与文件隔离
- 上传单个 `BED` 文件
- 上传单个 `GTF` 或 `GFF3` 文件
- 创建注释任务
- 服务器端执行注释
- 保留原始输入文件
- 保留生成结果文件
- 浏览任务列表
- 浏览任务详情
- 预览结果前几行
- 下载输入文件与输出文件
- 输出最近基因与区域分类结果

### 2.2 首版不做什么

- 批量提交多个 BED 文件
- 公网部署优化
- 管理员后台
- 团队/项目空间
- 高级可视化图表
- 外部任务队列
- 对象存储
- 多标签复杂注释输出

---

## 三、整体架构

### 3.1 架构分层

系统分为四层：

1. 前端界面层
2. 后端 API 与任务处理层
3. 数据存储层
4. 文件存储层

### 3.2 前端职责

前端负责：

- 登录
- 上传文件
- 提交任务
- 查看任务列表
- 查看任务详情
- 结果预览
- 文件下载入口

前端不负责：

- 注释计算
- 权限判断主逻辑
- 文件落盘

### 3.3 后端职责

后端负责：

- 登录与会话管理
- 用户鉴权
- 文件上传
- 文件下载授权
- 任务创建
- 任务状态流转
- BED/GTF/GFF3 解析
- 最近基因计算
- 区域分类
- 结果导出

### 3.4 数据库职责

SQLite 负责保存：

- 用户信息
- 文件元数据
- 任务记录

### 3.5 文件系统职责

本地磁盘负责保存：

- 上传的原始 BED 文件
- 上传的原始 GTF/GFF3 文件
- 注释明细结果
- 汇总结果

---

## 四、项目结构

### 4.1 结构原则

项目结构必须同时满足三件事：

- 根目录统一调度
- 前后端各自保留最少原生配置
- 不让环境定义散落到多个地方

### 4.2 推荐目录结构

```text
bed-annotator-web/
├─ pixi.toml
├─ README.md
├─ docs/
├─ backend/
│  ├─ pyproject.toml
│  ├─ alembic.ini
│  ├─ alembic/
│  ├─ app/
│  └─ tests/
└─ frontend/
   ├─ package.json
   ├─ vite.config.ts
   ├─ src/
   └─ index.html
```

### 4.3 配置边界

#### 根目录 `pixi.toml`

负责：

- Python 版本
- Node 版本
- 环境依赖入口
- 开发任务
- 测试任务
- 构建任务
- 联合启动任务

#### `backend/pyproject.toml`

负责：

- Python 项目依赖
- 可选的测试与工具配置
- 后端包定义

#### `frontend/package.json`

负责：

- 前端依赖声明
- 前端构建脚本定义

原则是：

`pixi` 管环境和统一入口；前后端各自原生配置只保留其工具链必须知道的内容。

---

## 五、Pixi 管理策略

### 5.1 统一入口

所有常用动作都从根目录执行：

- `pixi run backend-dev`
- `pixi run frontend-dev`
- `pixi run dev`
- `pixi run test`
- `pixi run build`

### 5.2 为什么必须统一用 Pixi

原因很简单：

- 避免 Python 与 Node 环境各自漂移
- 避免“当前机器能跑，换一台机器不能跑”
- 避免开发命令分散在多个目录下
- 让文档和实际操作路径一致

### 5.3 前端依赖策略

前端保留 `package.json`，但安装和执行方式统一通过 `pixi` 提供的 Node 环境进行。

也就是说：

- 仍然存在 `npm install`
- 但执行入口由 `pixi run ...` 统一包装

### 5.4 后端依赖策略

后端保留 `pyproject.toml`，作为 Python 项目定义入口。

也就是说：

- 仍然按标准 Python 项目组织
- 但 Python 解释器与开发命令由 `pixi` 环境提供

---

## 六、用户与权限模型

### 6.1 用户模型

首版只做本地账号体系。

用户字段：

- `id`
- `username`
- `password_hash`
- `is_active`
- `created_at`

### 6.2 登录方式

使用用户名密码登录，后端采用基于 Cookie 的会话机制。

不采用 JWT 的原因：

- 当前是本地/内网部署
- 浏览器使用场景下 Cookie 会话更直接
- 首版不需要引入额外复杂度

### 6.3 权限边界

权限规则如下：

- 用户只能看到自己的任务
- 用户只能下载自己的原始文件
- 用户只能下载自己任务生成的结果文件
- 用户不能查看他人的任务详情、预览和错误信息

首版不做管理员越权能力。

---

## 七、数据模型

### 7.1 `users`

用途：用户账户

字段：

- `id`
- `username`
- `password_hash`
- `is_active`
- `created_at`

### 7.2 `files`

用途：统一记录上传文件与结果文件

字段：

- `id`
- `user_id`
- `kind`
- `original_name`
- `stored_path`
- `size_bytes`
- `sha256`
- `created_at`

`kind` 取值：

- `bed`
- `annotation`
- `result`
- `summary`

### 7.3 `jobs`

用途：记录每次注释任务

字段：

- `id`
- `user_id`
- `status`
- `bed_file_id`
- `annotation_file_id`
- `result_file_id`
- `summary_file_id`
- `promoter_upstream`
- `promoter_downstream`
- `error_message`
- `created_at`
- `started_at`
- `finished_at`

`status` 取值：

- `queued`
- `running`
- `succeeded`
- `failed`

---

## 八、文件存储设计

### 8.1 存储原则

文件保留在服务器本地磁盘，且按用户与任务分目录组织。

### 8.2 推荐目录

```text
storage/
├─ uploads/
│  └─ <user_id>/
└─ results/
   └─ <user_id>/
      └─ <job_id>/
```

### 8.3 保存内容

上传阶段保存：

- BED 原始文件
- GTF/GFF3 原始文件

结果阶段保存：

- 注释明细表
- 结果汇总表

### 8.4 这样做的原因

- 用户隔离简单
- 路径规则直观
- 便于备份与清理
- 后续迁移对象存储时边界清晰

---

## 九、注释规则

### 9.1 输入

每次任务包含：

- 一个 BED 文件
- 一个 GTF 或 GFF3 文件
- 启动子窗口参数

### 9.2 区域分类

每个 peak 只输出一个主分类：

- `Promoter`
- `Exon`
- `Intron`
- `Intergenic`

### 9.3 默认启动子窗口

- 上游：`2000 bp`
- 下游：`500 bp`

### 9.4 分类优先级

如果一个 peak 可落入多个规则，则按以下顺序选择：

`Promoter > Exon > Intron > Intergenic`

### 9.5 最近基因

最近基因按与 `TSS` 的绝对距离计算。

即使分类为 `Intergenic`，也仍然输出最近基因。

---

## 十、结果输出

### 10.1 注释明细表

建议列：

- `chrom`
- `start`
- `end`
- `peak_name`
- `region_class`
- `nearest_gene_id`
- `nearest_gene_name`
- `nearest_gene_strand`
- `distance_to_tss`
- `overlapping_gene_count`

### 10.2 汇总表

建议列：

- `region_class`
- `peak_count`
- `fraction`

### 10.3 输出格式

默认使用 `TSV`，理由：

- 更适合生信表格
- 避免自由文本中的逗号干扰 CSV

---

## 十一、任务流程

### 11.1 上传流程

1. 用户上传 BED 文件
2. 后端落盘
3. 记录 `files(kind=bed)`
4. 用户上传 GTF/GFF3 文件
5. 后端落盘
6. 记录 `files(kind=annotation)`

### 11.2 任务创建流程

1. 用户提交文件 ID 与参数
2. 后端创建 `jobs(status=queued)`
3. 后端后台开始执行
4. 状态切到 `running`

### 11.3 处理流程

1. 解析 BED
2. 解析 GTF/GFF3
3. 计算最近基因
4. 计算区域分类
5. 写出明细结果
6. 写出汇总结果
7. 记录结果文件元数据
8. 状态切到 `succeeded`

### 11.4 失败流程

如果中途失败：

- 状态切到 `failed`
- 写入 `error_message`
- 在任务详情页展示错误

### 11.5 异步策略

首版使用进程内后台执行：

- FastAPI background task，或
- 本地线程池封装

不引入 Celery / Redis。

原因是当前场景不需要更重的基础设施。

---

## 十二、前端页面

### 12.1 登录页 `/login`

包含：

- 用户名输入
- 密码输入
- 登录失败提示

### 12.2 新建任务页 `/jobs/new`

包含：

- 上传 BED
- 上传 GTF/GFF3
- 设置启动子参数
- 提交任务

### 12.3 任务列表页 `/jobs`

包含：

- 任务状态
- 创建时间
- 文件名
- 参数摘要

### 12.4 任务详情页 `/jobs/:id`

包含：

- 当前状态
- 失败错误信息
- 文件信息
- 结果预览
- 汇总信息
- 下载链接

---

## 十三、API 设计

### 13.1 认证接口

- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`

### 13.2 文件接口

- `POST /api/files/upload`
- `GET /api/files/{file_id}/download`

### 13.3 任务接口

- `POST /api/jobs`
- `GET /api/jobs`
- `GET /api/jobs/{job_id}`
- `GET /api/jobs/{job_id}/preview`

这些接口已足够支撑首版页面。

---

## 十四、错误处理

后端必须明确处理以下情况：

- BED 少于三列
- BED 坐标非法
- GTF/GFF3 解析失败
- 关键注释字段缺失
- 染色体命名不匹配
- 空文件
- 文件过大
- 越权访问他人文件或任务

处理原则：

- API 直接返回清晰错误，或
- 任务失败时写入 `jobs.error_message`

---

## 十五、测试范围

首版至少覆盖：

- 登录与密码校验
- 会话保护
- 上传权限
- 下载权限
- BED 解析
- GTF 解析
- GFF3 解析
- 最近基因选择
- 分类优先级
- 结果导出
- 任务状态流转
- 详情与预览权限

此外，命令入口也要遵循 `pixi` 调度。

---

## 十六、文档策略

### 16.1 文档必须使用中文

包括：

- README
- 开发说明
- 部署说明
- 计划文档
- 设计文档

### 16.2 文档采用渐进披露

文档顺序采用：

1. 先讲总览
2. 再讲最常用命令
3. 再讲目录结构
4. 最后讲深入细节

避免一开始就给完整内部实现细节。

---

## 十七、最终设计结论

本项目最终采用以下方案：

- 项目类型：本地/内网 Web 工具
- 环境管理：根目录 `pixi.toml`
- 后端：`FastAPI + SQLite + 本地文件存储`
- 前端：`React + Vite`
- 后端配置：`backend/pyproject.toml`
- 前端配置：`frontend/package.json`
- 登录方式：基于 Cookie 的会话
- 注释方式：服务器端执行
- 文件策略：保留原始输入与结果文件

这是满足当前需求的最小充分方案。
