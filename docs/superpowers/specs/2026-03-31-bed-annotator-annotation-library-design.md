# BED Annotator Web 注释库与上传进度设计

## 概述

本设计在现有 BED Annotator Web 基础上，引入两个直接解决当前使用痛点的能力：

1. 服务器预置注释库  
目标是避免每次创建任务时重复上传超大的 `GTF/GFF3` 文件。

2. BED 上传进度条  
目标是让大 BED 文件上传过程可见，减少“页面卡住”或“无法判断是否仍在上传”的问题。

本轮不建设完整后台管理页面，也不引入复杂索引缓存系统。实现边界严格收敛为：
- 后端提供注释库数据模型、查询接口和命令行导入工具
- 前端新建任务页改为“上传 BED + 选择注释版本”
- 前端为 BED 上传增加进度条

## 目标

完成后，系统的任务创建路径变为：

1. 部署者先在服务器上导入一个或多个注释版本
2. 用户登录后上传 BED
3. 用户从预置注释库中选择一个注释版本
4. 前端显示 BED 上传进度
5. 后端创建任务并引用选中的注释版本

## 非目标

本轮明确不做以下内容：

- 注释库网页管理后台
- 注释库删除、编辑、停用页面
- 注释文件在线上传页面
- GTF/GFF3 预解析索引缓存
- 分块上传
- 多文件并行上传
- 任务批量创建

## 总体方案

### 方案选择

采用“服务器注释库 + 命令行导入 + 前端下拉选择”的方案。

原因：
- 直接解决重复上传大 GTF 的问题
- 不引入后台页面复杂度
- 与当前 SQLite + 本地文件存储架构兼容
- 部署者可控，适合本地或内网使用场景

### 使用方式

部署者执行：

```bash
pixi run annotation-import --name hg38-gencode-v46 --species human --build hg38 --file /data/hg38.gtf
```

用户执行：

1. 登录
2. 选择 BED 文件
3. 从下拉框选择注释版本
4. 查看上传进度
5. 提交任务

## 数据模型

新增表：`annotation_references`

建议字段：

- `id`
- `name`
- `species`
- `genome_build`
- `source_filename`
- `stored_path`
- `file_size`
- `sha256`
- `is_active`
- `created_at`

字段含义：

- `name`：用户可读名称，例如 `hg38-gencode-v46`
- `species`：物种，例如 `human`
- `genome_build`：版本，例如 `hg38`
- `source_filename`：导入时原始文件名
- `stored_path`：服务器本地保存路径
- `file_size`：文件字节数
- `sha256`：文件摘要，用于去重和核对
- `is_active`：是否可选

### 任务模型调整

任务表新增字段：

- `annotation_reference_id`

当前的 `annotation_file_id` 保留用于兼容已有历史记录，但新任务优先使用 `annotation_reference_id`。

任务创建规则：

- 如果请求中给出 `annotation_reference_id`，则使用注释库条目
- 该条目必须存在且处于可用状态
- 当前新建任务页只走注释库，不再上传 GTF/GFF3

## 文件存储

新增目录：

```text
backend/data/annotations/
```

导入后的注释文件保存到：

```text
backend/data/annotations/<annotation_reference_id>/<original_filename>
```

原因：
- 目录结构稳定
- 后续替换或停用单个注释版本更容易
- 与当前上传目录和结果目录分开

## 后端能力

### 1. 注释库导入工具

新增命令行入口：

```bash
pixi run annotation-import --name ... --species ... --build ... --file ...
```

导入流程：

1. 校验输入文件存在且扩展名为 `gtf/gff3/gff`
2. 复制到注释库目录
3. 计算文件大小和 `sha256`
4. 在 `annotation_references` 表中登记
5. 返回导入成功信息

首版不做复杂重复导入策略，约束为：
- 如果同名注释版本已存在，则拒绝导入

### 2. 注释库查询接口

新增接口：

- `GET /api/annotation-references`

返回当前可选注释版本列表，至少包含：

- `id`
- `name`
- `species`
- `genome_build`

前端只展示 `is_active = true` 的条目。

### 3. 任务创建接口

`POST /api/jobs` 的请求结构调整为支持：

- `bed_file_id`
- `annotation_reference_id`
- `promoter_upstream`
- `promoter_downstream`

校验规则：

- `bed_file_id` 必须是当前用户的 BED 文件
- `annotation_reference_id` 必须存在且可用

### 4. 任务执行器

任务执行时，注释文件来源改为：

- 如果 `annotation_reference_id` 不为空，则直接读取预置注释文件
- 否则走旧的 `annotation_file_id` 兼容逻辑

这样可以兼容已有测试与历史记录，同时让新流程收敛到注释库模式。

## 前端能力

### 1. 新建任务页

当前页面：
- 上传 BED
- 上传 GTF/GFF3

改为：
- 上传 BED
- 选择注释版本

页面加载时请求：

- `GET /api/annotation-references`

页面展示：
- 注释版本下拉框
- 名称、物种、版本组合展示

### 2. BED 上传进度条

上传 BED 时显示：

- 百分比
- “上传中”状态

实现要求：
- 只给 BED 上传做进度
- 上传完成后再继续创建任务
- 上传失败时显示错误信息并允许重试

由于浏览器标准 `fetch` 对上传进度支持不足，本轮前端上传实现改为可监听进度事件的方式，例如 `XMLHttpRequest`。

### 3. 用户交互流程

用户点击“提交并创建任务”后：

1. 开始上传 BED
2. 显示上传进度
3. 上传完成后拿到 `bed_file_id`
4. 请求创建任务，带上 `annotation_reference_id`
5. 跳转到任务详情页

## 接口设计

### 注释库列表

`GET /api/annotation-references`

响应示例：

```json
[
  {
    "id": 1,
    "name": "hg38-gencode-v46",
    "species": "human",
    "genome_build": "hg38"
  }
]
```

### 新建任务

`POST /api/jobs`

请求示例：

```json
{
  "bed_file_id": 12,
  "annotation_reference_id": 1,
  "promoter_upstream": 2000,
  "promoter_downstream": 500
}
```

## 错误处理

后端需要明确处理：

- 注释版本不存在
- 注释版本被停用
- 注释文件磁盘缺失
- 导入文件路径不存在
- 导入扩展名不合法
- 同名注释版本重复导入

前端需要明确处理：

- 注释版本列表加载失败
- BED 上传失败
- 任务创建失败
- 上传中断

## 测试要求

本轮至少覆盖：

- 注释库导入成功
- 重复名称导入失败
- 注释库列表接口返回可用条目
- 新建任务使用 `annotation_reference_id`
- 任务执行器能从注释库路径读取文件
- 新建任务页加载注释版本列表
- BED 上传进度状态更新

## 文档要求

README 需要补充：

- 如何导入注释版本
- 如何查看当前可用注释版本
- 新建任务时不再上传 GTF/GFF3
- 大 BED 上传时会显示进度条

## 兼容性说明

为降低迁移风险，本轮保留旧字段和旧路径兼容能力：

- `annotation_file_id` 暂不删除
- 任务执行器同时支持新旧两种注释来源

但前端默认只走新路径：

- 上传 BED
- 选择预置注释版本

## 完成标准

满足以下条件时视为完成：

1. 部署者可通过命令行导入多个注释版本
2. 前端新建任务页能列出并选择注释版本
3. 用户无需再上传 GTF/GFF3 即可创建任务
4. BED 上传过程可见进度
5. 后端测试和前端构建验证通过
