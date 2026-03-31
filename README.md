# BED Annotator Web

一个面向本地或内网部署的 BED 注释 Web 工具。

## 最短路径

### 开发启动

```bash
pixi install
export BED_ANNOTATOR_SESSION_SECRET="replace-this-with-a-local-secret"
pixi run dev
```

开发入口：
- 前端：`http://127.0.0.1:5173`
- 后端：`http://127.0.0.1:8000`

### 生产启动

```bash
pixi install
export BED_ANNOTATOR_SESSION_SECRET="replace-this-with-a-local-secret"
pixi run build
pixi run backend-prod
```

生产入口：
- 单服务地址：`http://服务器IP:8000`

说明：
- `backend-prod` 会直接托管前端构建产物
- 不再依赖 `nginx` 才能跑起来
- 前端路由会回退到 `index.html`

## 当前能力

- 用户登录
- 上传单个 BED 文件
- 上传单个 GTF/GFF3 文件
- 创建注释任务
- 查看任务列表
- 查看任务详情与结果预览

## 常用命令

```bash
pixi run dev
pixi run backend-dev
pixi run backend-prod
pixi run backend-create-user
pixi run frontend-build
pixi run backend-test
pixi run test
```

命令说明：
- `dev`：一条命令同时启动前后端开发服务
- `backend-dev`：仅启动后端开发服务
- `backend-prod`：以单服务方式启动生产模式
- `backend-create-user`：创建本地登录用户
- `frontend-build`：生成前端生产构建产物
- `backend-test`：运行全部后端测试
- `test`：运行后端测试与前端构建校验

## 首次使用

当前项目没有注册页。第一次使用前先创建用户：

```bash
pixi run backend-create-user
```

脚本会要求输入：
- `username`
- `password`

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
```

## 验证

当前已验证：
- `pixi run backend-test`
- `pixi run frontend-build`
- `pixi run test`

最近一次结果：
- 后端测试 `46 passed`
- 前端构建通过
- 聚合测试通过
