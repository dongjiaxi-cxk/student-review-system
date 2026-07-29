# 📚 学生期末复习做题系统

> Student Final Exam Review System

一个基于 **Vue3 + FastAPI + MySQL** 的前后端分离 Web 全栈项目，为学生提供在线题库练习、模拟考试、错题整理、学习记录等功能，同时为管理员提供题库、用户、课程等后台管理功能。

---

## ✨ 功能特性

### 学生端
- 📝 **在线刷题** — 支持单选题、多选题、判断题，按课程/章节筛选
- 📋 **模拟考试** — 随机组卷、倒计时、自动评分
- ❌ **错题本** — 自动收集错题，支持重做练习
- ⭐ **收藏题目** — 收藏重点题目，随时回顾
- 📊 **学习记录** — 答题趋势图表、正确率统计
- 👤 **个人信息** — 修改邮箱、密码

### 管理端
- 👥 **用户管理** — 查看、禁用、删除用户
- 📚 **课程管理** — 课程增删改查
- 📝 **题库管理** — 添加/编辑/删除题目，支持批量导入
- 📋 **试卷管理** — 创建考试、设置时长、选择题目
- 📈 **数据统计** — 用户活跃度、正确率、热门题目

---

## 🛠 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vue Router 4 + Axios + Element Plus + ECharts |
| 后端 | FastAPI + SQLAlchemy + Pydantic + JWT (python-jose) |
| 数据库 | MySQL 8.0 |
| 构建 | Vue CLI 5 (Webpack) |

---

## 📋 环境要求

在开始之前，请确保你的电脑上已安装以下软件：

| 软件 | 版本要求 | 下载地址 |
|------|---------|----------|
| **Python** | 3.8+ | https://www.python.org/downloads/ |
| **Node.js** | 16+ | https://nodejs.org/ |
| **MySQL** | 8.0 | https://dev.mysql.com/downloads/ |
| **Git** | 最新版 | https://git-scm.com/ |

> ⚠️ 安装 Python 和 Node.js 时，请勾选 **"添加到 PATH"** 选项。

---

## 🚀 快速开始

### 第一步：克隆项目

```bash
git clone <仓库地址>
cd student-review-system
```

### 第二步：配置数据库

1. **确保 MySQL 服务已启动**

   Windows: 以管理员身份运行 CMD，输入：
   ```bash
   net start MySQL80
   ```

2. **创建数据库**

   打开 MySQL 命令行或 MySQL Workbench，执行：
   ```sql
   CREATE DATABASE student_review_system DEFAULT CHARACTER SET utf8mb4;
   ```

3. **配置数据库连接**

   进入后端目录，复制配置文件并修改：
   ```bash
   cd student-review-server
   copy .env.example .env
   ```

   用文本编辑器打开 `.env` 文件，修改为你的 MySQL 信息：
   ```env
   DB_USER=root
   DB_PASS=你的MySQL密码
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=student_review_system
   ```

### 第三步：安装依赖

```bash
# 安装后端 Python 依赖
cd student-review-server
pip install -r requirements.txt

# 安装前端 Node.js 依赖
cd ../student-review-web
npm install
```

### 第四步：启动项目

**方式一：一键启动（推荐）**

回到项目根目录，双击运行 `start.bat`

**方式二：手动启动（需要两个终端窗口）**

终端 1 — 启动后端：
```bash
cd student-review-server
python -m uvicorn app.main:app --reload --port 8000
```

终端 2 — 启动前端：
```bash
cd student-review-web
npm run serve
```

### 第五步：访问系统

打开浏览器访问：**http://localhost:8080**

---

## 🔑 测试账号

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | `admin` | `admin123` | 可访问管理后台所有功能 |
| 学生 | `student` | `123456` | 可访问学生端所有功能 |

> 首次启动时系统会自动创建这两个账号和示例数据（4门课程、40道题目、2套试卷）。

---

## 📁 项目结构

```
├── student-review-server/          # FastAPI 后端
│   ├── app/
│   │   ├── main.py                 # 应用入口
│   │   ├── database.py             # 数据库连接配置
│   │   ├── models/                 # 数据库模型 (8张表)
│   │   ├── schemas/                # 请求/响应数据模型
│   │   ├── routers/                # API 路由 (9个模块)
│   │   └── utils/
│   │       ├── auth.py             # JWT 认证
│   │       └── seed_data.py        # 种子数据
│   ├── .env.example                # 数据库配置模板
│   └── requirements.txt            # Python 依赖
│
├── student-review-web/             # Vue3 前端
│   ├── src/
│   │   ├── api/                    # Axios 接口封装
│   │   ├── router/                 # 路由配置
│   │   ├── views/                  # 页面组件
│   │   │   ├── Login.vue
│   │   │   ├── Home.vue
│   │   │   ├── QuestionPractice.vue
│   │   │   └── admin/              # 管理端页面
│   │   ├── App.vue
│   │   └── main.js
│   ├── public/
│   │   └── index.html
│   └── package.json
│
├── init.sql                        # 数据库初始化脚本（可选）
├── start.bat                       # Windows 一键启动
├── stop.bat                        # Windows 停止服务
└── README.md                       # 本文件
```

---

## 🔌 API 接口

后端提供 **37 个 RESTful API** 接口，启动后可访问自动生成的文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 接口模块概览

| 模块 | 路径前缀 | 接口数 | 说明 |
|------|---------|--------|------|
| 认证 | `/api/auth` | 4 | 注册、登录、个人信息 |
| 课程 | `/api/courses` | 5 | 课程 CRUD |
| 题目 | `/api/questions` | 8 | 题目 CRUD、刷题、批量导入 |
| 答题 | `/api/answers` | 2 | 提交答案、答题记录 |
| 收藏 | `/api/favorites` | 4 | 收藏管理 |
| 错题 | `/api/wrong-questions` | 3 | 错题本管理 |
| 考试 | `/api/exams` | 8 | 考试全流程 |
| 统计 | `/api/statistics` | 3 | 仪表盘、趋势、管理统计 |
| 用户 | `/api/users` | 4 | 用户管理（管理员） |

---

## ⚙️ 配置说明

### 数据库配置

数据库连接信息通过 `.env` 文件配置（位于 `student-review-server/.env`）：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DB_USER` | MySQL 用户名 | `root` |
| `DB_PASS` | MySQL 密码 | `123456` |
| `DB_HOST` | MySQL 主机 | `localhost` |
| `DB_PORT` | MySQL 端口 | `3306` |
| `DB_NAME` | 数据库名 | `student_review_system` |

> 如果不创建 `.env` 文件，系统将使用上述默认值。

### 端口配置

| 服务 | 端口 | 说明 |
|------|------|------|
| 前端 | 8080 | Vue3 开发服务器 |
| 后端 | 8000 | FastAPI 服务 |

---

## ❓ 常见问题

### Q: 启动后端报错 "Can't connect to MySQL server"
MySQL 服务未启动。以管理员身份运行 CMD：
```bash
net start MySQL80
```

### Q: 前端显示 "网络连接失败"
后端未启动或端口被占用。确认后端窗口是否正常运行，或检查 8000 端口：
```bash
netstat -ano | findstr ":8000"
```

### Q: npm install 报错
尝试清除缓存后重试：
```bash
npm cache clean --force
npm install
```

### Q: 如何重置数据库？
删除数据库后重新创建，启动后端时会自动建表和填充种子数据：
```sql
DROP DATABASE student_review_system;
CREATE DATABASE student_review_system DEFAULT CHARACTER SET utf8mb4;
```

---

## 📜 License

MIT
