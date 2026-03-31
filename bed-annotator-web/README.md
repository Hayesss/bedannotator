# BED Annotator Web

面向本地或内网部署的 BED 注释工具。当前版本支持：

- 用户登录
- 上传单个 BED 文件
- 使用服务器预置的 GTF/GFF3 注释版本创建任务
- 输出最近基因与 `Promoter / Exon / Intron / Intergenic` 分类
- 查看任务状态、结果预览和下载结果文件

## 项目原则

- 环境统一由 `pixi` 管理
- 文档统一使用中文
- 实现优先保持简单直接

## 快速开始

### 1. 安装环境

```bash
pixi install
```

### 2. 配置会话密钥

```bash
export BED_ANNOTATOR_SESSION_SECRET="replace-this-with-a-random-secret"
```

### 3. 创建登录用户

```bash
pixi run backend-create-user
```

### 4. 导入注释版本

```bash
pixi run annotation-import --name hg38-gencode-v46 --species human --build hg38 --file /data/hg38.gtf
```

导入后，注释文件会复制到服务器本地注释库目录，并登记到数据库。

### 5. 开发模式启动

```bash
pixi run dev
```

默认地址：

- 前端：`http://127.0.0.1:5173`
- 后端：`http://127.0.0.1:8000`

### 6. 生产模式启动

```bash
pixi run build
pixi run backend-prod
```

生产模式下由 FastAPI 直接托管前端构建产物，不依赖 `nginx`。

## 使用流程

### 用户侧

1. 登录系统
2. 进入“新建任务”
3. 选择 BED 文件
4. 选择预置注释版本
5. 设置启动子窗口参数
6. 提交任务并查看上传进度
7. 在任务详情页查看预览和下载结果

### 部署侧

1. 安装依赖并配置 `BED_ANNOTATOR_SESSION_SECRET`
2. 创建登录用户
3. 使用 `annotation-import` 导入一个或多个注释版本
4. 启动服务

## 常用命令

```bash
pixi run dev
pixi run backend-dev
pixi run backend-prod
pixi run backend-create-user
pixi run annotation-import --name <name> --species <species> --build <build> --file <path>
pixi run frontend-build
pixi run backend-test
pixi run test
```

## 项目结构

```text
bed-annotator-web/
├── pixi.toml
├── README.md
├── backend/
│   ├── pyproject.toml
│   ├── alembic/
│   ├── app/
│   │   ├── api/
│   │   ├── annotation/
│   │   ├── auth/
│   │   ├── bootstrap/
│   │   ├── jobs/
│   │   ├── models/
│   │   └── schemas/
│   └── tests/
└── frontend/
    ├── package.json
    ├── vite.config.ts
    └── src/
```

## 验证

提交前建议至少执行：

```bash
pixi run backend-test
pixi run frontend-build
pixi run test
```
