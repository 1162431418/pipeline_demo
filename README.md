# 数据流编排工具

一个简单而强大的可视化数据流编排工具，允许用户通过拖拽节点来构建数据处理管道。无需编写代码，只需拖拽、连接、配置即可完成复杂的数据处理任务。

## 功能特点

- **拖拽式操作**：从左侧面板拖拽节点到画布，快速构建数据处理流程
- **节点连接**：将节点右侧的圆形连接点拖拽到其他节点来建立数据流连接
- **属性编辑**：点击任意节点，在右侧面板编辑其配置参数
- **多种数据处理节点**：
  - 文件读取：支持读取 CSV 文件
  - 文件保存：支持将处理结果保存为 CSV 文件
  - 重命名列：将列重命名为新名称
  - 删除列：移除指定的列
  - 去重：基于所有列或指定列去除重复数据
  - 过滤：根据条件筛选数据（支持多种运算符）
  - 类型转换：更改列的数据类型（支持 int、float、str、bool、datetime）
  - 选择列：只保留指定的列
  - 排序：按指定列对数据进行排序
  - 限制行数：限制输出数据的行数
- **保存和加载**：将数据流定义保存到服务器，随时加载继续编辑
- **执行数据流**：一键执行整个数据处理流程，并自动下载处理结果
- **文件管理**：支持上传、预览、删除数据文件

## 技术栈

### 后端

- **FastAPI**：高性能 Python Web 框架，提供 RESTful API
- **Pandas**：强大的数据处理和分析库
- **Pydantic**：数据验证和序列化
- **Uvicorn**：ASGI 服务器

### 前端

- **Vue 3**：渐进式 JavaScript 框架
- **Vite**：现代化的前端构建工具
- **Tailwind CSS**：实用优先的 CSS 框架
- **Axios**：HTTP 客户端
- **Pinia**：状态管理库

## 快速开始

### 使用 uv 管理 Python 依赖（推荐）

uv 是一个极速的 Python 包管理器，比 pip 快 10-100 倍。

#### 1. 安装 uv（如果未安装）

**Windows:**

```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### 2. 创建虚拟环境并安装依赖

```bash
# 进入项目目录
cd pipeline_demo

# 创建虚拟环境并安装所有依赖（自动从 pyproject.toml 读取）
uv sync

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
```

#### 3. 安装开发依赖（可选）

```bash
uv sync --extra dev
# 或
uv pip install -e ".[dev]"
```

### 备选方案：使用 pip

如果不想使用 uv，也可以使用传统的 pip：

```bash
cd backend
pip install -r requirements.txt
```

### 启动后端服务

```bash
# 使用 uv 运行
uv run python backend/main.py

# 或激活虚拟环境后
.venv\Scripts\activate
python backend/main.py
```

后端服务将在 http://localhost:8000 启动

### 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端服务将在 http://localhost:3000 启动

### 打开浏览器

访问 http://localhost:3000 开始使用

## 使用说明

### 创建数据流

1. 从左侧面板拖拽节点到画布区域
2. 点击画布上的节点，在右侧面板编辑属性配置
3. 拖拽节点右侧的圆形连接点到其他节点来建立数据流连接
4. 点击顶部菜单的"保存"按钮保存当前数据流
5. 点击"执行"按钮运行数据流，处理完成后自动下载结果

### 节点说明

节点分为两类：**文件节点**（用于文件读写）和**数据处理节点**（用于数据转换和清洗）。

#### 文件节点

| 节点类型 | 功能描述 | 主要配置项 |
|---------|---------|-----------|
| 文件读取 | 读取 CSV 格式的数据文件 | file_path, encoding |
| 文件保存 | 将处理结果保存为 CSV 文件 | filename |

#### 数据处理节点

| 节点类型 | 功能描述 | 主要配置项 |
|---------|---------|-----------|
| 重命名列 | 将列重命名为新名称 | renames (字典，old_name: new_name) |
| 删除列 | 移除指定的列 | columns (列表) |
| 去重 | 去除重复数据 | columns (可选，指定去重列) |
| 过滤 | 根据条件筛选数据 | conditions (条件列表) |
| 类型转换 | 更改列的数据类型 | dtype_mappings (字典，column: type) |
| 选择列 | 只保留指定的列 | columns (列表) |
| 排序 | 按指定列排序数据 | sort_columns, ascending |
| 限制行数 | 限制输出行数 | limit |

### 过滤条件运算符

过滤节点支持以下运算符：

- `==`：等于
- `!=`：不等于
- `>`：大于
- `<`：小于
- `>=`：大于等于
- `<=`：小于等于
- `contains`：包含（字符串）
- `startswith`：startswith（字符串）
- `endswith`：endswith（字符串）

### 条件组合

过滤节点支持多个条件的组合，默认使用 AND 逻辑（所有条件都满足才保留）。

## uv 常用命令

```bash
# 添加新依赖
uv add fastapi
uv add pytest --dev

# 升级依赖
uv update

# 移除依赖
uv remove package_name

# 查看已安装的包
uv pip list

# 导出 requirements.txt（用于与其他工具兼容）
uv pip freeze > requirements.txt

# 运行命令（无需激活虚拟环境）
uv run python backend/main.py
uv run pytest
```

## API 文档

### 文件管理

#### 上传文件
```
POST /api/upload
Content-Type: multipart/form-data
Body: file (CSV文件)

响应:
{
  "file_id": "uuid",
  "filename": "原始文件名",
  "file_path": "文件保存路径",
  "size": 文件大小(字节)
}
```

#### 预览文件
```
POST /api/preview
Content-Type: multipart/form-data
Body: file (CSV/Excel文件)

响应:
{
  "columns": [{"name": "列名", "dtype": "数据类型"}],
  "rows": 总行数,
  "preview": [前5行数据]
}
```

#### 列出已上传文件
```
GET /api/files

响应:
[
  {
    "filename": "文件名",
    "size": 文件大小,
    "created_time": 创建时间
  }
]
```

#### 删除文件
```
DELETE /api/files/{filename}

响应:
{"message": "文件删除成功"}
```

### 数据流管理

#### 保存数据流
```
POST /api/dataflows
Content-Type: application/json
Body:
{
  "name": "数据流名称",
  "nodes": [
    {
      "id": "节点ID",
      "type": "节点类型",
      "name": "节点名称",
      "position": {"x": x坐标, "y": y坐标},
      "config": { ... }
    }
  ],
  "connections": [
    {
      "source": "源节点ID",
      "target": "目标节点ID"
    }
  ]
}

响应:
{
  "id": "数据流ID",
  "message": "数据流保存成功",
  "storage_path": "文件保存路径"
}
```

#### 获取数据流列表
```
GET /api/dataflows

响应:
[
  {
    "id": "数据流ID",
    "name": "数据流名称",
    "node_count": 节点数量,
    "connection_count": 连接数量
  }
]
```

#### 获取单个数据流
```
GET /api/dataflows/{dataflow_id}

响应:
{
  "id": "数据流ID",
  "name": "数据流名称",
  "nodes": [...],
  "connections": [...]
}
```

#### 删除数据流
```
DELETE /api/dataflows/{dataflow_id}

响应:
{"message": "数据流删除成功"}
```

### 执行数据流

#### 执行数据流
```
POST /api/execute
Content-Type: application/json
Body:
{
  "dataflow_id": "数据流ID"  // 或
  "dataflow": { 数据流定义 }
}

响应:
{
  "success": true,
  "results": { 节点ID: 处理结果 },
  "output_file": "输出文件名"
}
```

#### 下载结果文件
```
GET /download/{filename}

响应: 文件下载
```

## 项目结构

```
pipeline_demo/
├── pyproject.toml          # uv 项目配置和依赖管理
├── requirements.txt        # pip 兼容的依赖列表（自动生成）
├── .venv/                  # uv 创建的虚拟环境
├── .gitignore
├── README.md
├── backend/
│   ├── main.py            # FastAPI 入口，包含所有 API 路由
│   ├── processing/
│   │   ├── nodes.py       # 节点处理逻辑，定义所有数据处理节点
│   │   └── engine.py      # 执行引擎，处理数据流执行顺序和执行逻辑
│   └── temp/              # 临时文件目录
│       ├── uploads/       # 用户上传的文件
│       ├── outputs/       # 执行的输出文件
│       └── dataflow_*.json # 保存的数据流定义
└── frontend/
    ├── src/
    │   ├── main.js        # Vue 应用入口
    │   ├── App.vue        # 主应用组件，包含整体布局
    │   ├── style.css      # 全局样式
    │   ├── api/
    │   │   └── index.js   # API 调用封装
    │   └── components/
    │       ├── NodePanel.vue        # 节点面板，显示可用的节点类型
    │       ├── DataFlowCanvas.vue   # 画布组件，处理拖拽和连接
    │       └── NodeProperties.vue   # 属性面板，编辑选中节点的配置
    ├── index.html
    ├── vite.config.js     # Vite 构建配置
    ├── tailwind.config.js # Tailwind CSS 配置
    └── package.json       # npm 项目配置
```

## 开发指南

### 添加新节点

1. **在后端添加节点类** (`backend/processing/nodes.py`):
   - 继承 `BaseNode` 类
   - 实现 `process` 方法处理数据
   - 在 `NODE_TYPES` 字典中注册节点类型

2. **在前端添加节点** (`frontend/src/App.vue`):
   - 在 `getNodeName` 函数中添加节点名称
   - 在 `getDefaultConfig` 函数中添加默认配置

3. **添加属性编辑组件** (`frontend/src/components/NodeProperties.vue`):
   - 根据节点类型渲染对应的编辑表单

### 运行测试

```bash
# 使用 uv 运行测试
uv run pytest

# 或激活虚拟环境后
pytest
```

## 注意事项

- 这是一个演示项目，生产环境使用需要添加错误处理、用户认证等
- 临时文件会保存在 `backend/temp` 目录下
- 执行结果会自动下载为 CSV 文件
- 推荐使用 uv 管理 Python 依赖，体验极速安装
- 支持 CSV 和 Excel 文件预览
- 数据流执行失败时会返回详细错误信息
