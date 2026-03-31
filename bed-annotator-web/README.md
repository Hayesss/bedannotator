# BED Annotator Web

一个面向本地或内网部署的 BED 注释 Web 工具。

首版能力：
- 用户登录
- 上传单个 BED 文件
- 上传单个 GTF/GFF3 文件
- 创建注释任务
- 查看任务列表
- 查看任务详情与结果预览

## 当前状态

当前已完成：
- 后端认证、文件上传、Jobs API、BED/GTF/GFF3 解析、区域分类、结果导出
- 前端登录页、任务列表页、新建任务页、任务详情页
- `pixi` 统一管理 Python 与 Node 环境

当前未完成：
- 浏览器端的完整端到端自动化测试
- 结果文件下载按钮
- 批量任务

## 项目结构

```text
bed-annotator-web/
├── pixi.toml
├── README.md
├── backend/
│   ├── pyproject.toml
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
        ├── components/
        ├── lib/
        └── pages/
```

说明：
- `backend/app/api` 负责认证、文件上传和任务接口
- `backend/app/annotation` 负责 BED/GTF/GFF3 解析、索引、分类和导出
- `backend/app/bootstrap` 负责本地开发辅助脚本
- `frontend/src/pages` 负责登录、任务列表、新建任务和任务详情页面
- `frontend/src/lib` 负责 API 调用和会话状态

## 开发联调

### 1. 准备环境

在项目根目录执行：

```bash
pixi install
```

必须先配置后端会话密钥：

```bash
export BED_ANNOTATOR_SESSION_SECRET="replace-this-with-a-local-secret"
```

Windows PowerShell 可写成：

```powershell
$env:BED_ANNOTATOR_SESSION_SECRET="replace-this-with-a-local-secret"
```

### 2. 创建本地登录用户

当前项目还没有注册页面。联调前先手动创建一个用户：

```bash
pixi run backend-create-user
```

脚本会交互式要求输入：
- `username`
- `password`

### 3. 启动后端

```bash
pixi run backend-dev
```

默认地址：
- `http://127.0.0.1:8000`

健康检查：

```bash
curl http://127.0.0.1:8000/health
```

预期返回：

```json
{"status":"ok"}
```

### 4. 启动前端

新开一个终端，在项目根目录执行：

```bash
pixi run frontend-dev
```

默认地址：
- `http://127.0.0.1:5173`

说明：
- Vite 已代理 `/api` 和 `/health` 到 `http://127.0.0.1:8000`
- 浏览器开发联调时不需要额外设置 `VITE_API_BASE`

### 5. 联调路径

建议按下面顺序验证：

1. 打开前端登录页
2. 使用刚创建的用户登录
3. 进入任务列表页
4. 进入“新建任务”页
5. 选择 BED 与 GTF/GFF3 文件并提交
6. 跳转到任务详情页
7. 查看任务状态与结果预览

## 常用命令

```bash
pixi run backend-dev
pixi run backend-create-user
pixi run frontend-dev
pixi run backend-test
pixi run frontend-build
pixi run test
```

命令说明：
- `backend-dev`：启动 FastAPI 开发服务
- `backend-create-user`：创建本地登录用户
- `frontend-dev`：启动 Vite 开发服务
- `backend-test`：运行全部后端测试
- `frontend-build`：执行前端构建校验
- `test`：执行后端测试与前端构建校验

## 联调约束

- 后端默认允许 `http://127.0.0.1:5173` 和 `http://localhost:5173`
- 前端所有请求都携带 `credentials: "include"`
- 如果前后端分开部署，可以通过 `VITE_API_BASE` 指定后端地址
- 如果需要自定义跨域来源，可以设置 `BED_ANNOTATOR_CORS_ORIGINS`，多个来源用逗号分隔

## 验证记录

当前已完成的验证：
- `pixi run backend-test`
- `pixi run frontend-build`
- `pixi run test`

最近一次验证预期：
- 后端测试全部通过
- 前端生产构建通过
- 聚合测试任务通过
