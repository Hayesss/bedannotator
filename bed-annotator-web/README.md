# BED Annotator Web

> 本文件以 UTF-8 with BOM 保存，便于 Windows PowerShell 正确显示中文。

## 概览

这是 BED Annotator Web 的最小化 Pixi 工作区骨架。

- 后端只提供 `GET /health`
- 前端只展示登录壳
- 暂不包含任何注释逻辑

## 常用 Pixi 命令

在项目根目录执行：

```bash
pixi run backend-dev
pixi run frontend-dev
pixi run build
pixi run test
```

- `backend-dev` 启动后端开发服务
- `frontend-dev` 启动前端开发服务
- `build` 执行前端构建
- `test` 执行后端导入检查和前端构建检查

## 结构

```text
bed-annotator-web/
├── pixi.toml
├── .gitignore
├── backend/
│   ├── pyproject.toml
│   └── app/
│       ├── __init__.py
│       └── main.py
└── frontend/
    ├── package.json
    ├── package-lock.json
    ├── tsconfig.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── main.tsx
        └── styles.css
```

## 细节

- `pixi.toml` 统一管理运行入口和环境依赖
- `backend/pyproject.toml` 保留 Python 打包信息，并通过包发现配置让 `app` 可被导入和打包
- `frontend/package.json` 只保留依赖声明，安装和执行入口都通过 Pixi 触发
- `frontend/package-lock.json` 用于保证前端依赖可重复安装，Pixi 任务改用 `npm ci`
- `.gitignore` 只排除生成物和缓存，避免本地环境污染仓库

### 前置缺失检查

在创建这些文件前，以下路径都不存在：

```powershell
if (Test-Path '.\pixi.toml') { 'pixi.toml: exists' } else { 'pixi.toml: missing' }
if (Test-Path '.\backend\app\__init__.py') { 'backend/app/__init__.py: exists' } else { 'backend/app/__init__.py: missing' }
if (Test-Path '.\frontend\tsconfig.json') { 'frontend/tsconfig.json: exists' } else { 'frontend/tsconfig.json: missing' }
if (Test-Path '.\.gitignore') { '.gitignore: exists' } else { '.gitignore: missing' }
if (Test-Path '.\frontend\package-lock.json') { 'frontend/package-lock.json: exists' } else { 'frontend/package-lock.json: missing' }
```

### 生成记录

`frontend/package-lock.json` 是用下面的命令生成的：

```bash
npm install --package-lock-only --ignore-scripts --no-audit --no-fund
```

### 验证记录

- 后端 Pixi 任务尝试：`wsl.exe -d Ubuntu-22.04 bash -lc "cd /mnt/c/Users/Administrator/Documents/'New project'/.worktrees/bed-annotator-web/bed-annotator-web && ~/.pixi/bin/pixi run backend-test"`
- 前端 Pixi 任务尝试：`wsl.exe -d Ubuntu-22.04 bash -lc "cd /mnt/c/Users/Administrator/Documents/'New project'/.worktrees/bed-annotator-web/bed-annotator-web && ~/.pixi/bin/pixi run frontend-build"`
- 结果：当前 shell 环境里的 `wsl.exe` 直接返回 `-1`，并且只输出了乱码形式的帮助信息，所以没法继续验证 Pixi 本身。
