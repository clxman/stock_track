# 股票K线跟踪系统

股票K线跟踪系统，支持A股和港股，提供K线展示、买卖点标记、感悟记录、时间线浏览和价格监控功能。

## 功能特性

- **K线展示**: 日线K线图，支持A股和港股
- **标记系统**: 买入点、卖出点、感悟标记
- **标记编辑**:
  - 买入点: 价格、理由、类型(长期/波动)、止损、止盈
  - 卖出点: 价格、理由、类型
  - 感悟: 内容记录
- **时间线**: 按股票或全局聚合查看，支持Markdown导出
- **价格监控**: 每30分钟检查一次，支持邮件和微信通知

## 技术栈

### 后端
- Python 3.11+
- FastAPI
- SQLAlchemy 2.0
- PostgreSQL
- AKShare (股票数据)
- APScheduler (定时任务)

### 前端
- React 18 + TypeScript
- Ant Design
- ECharts
- Zustand

## 快速开始

### Docker方式 (推荐)

```bash
# 复制环境变量配置
cp backend/.env.example .env

# 启动服务
docker-compose up -d

# 访问 http://localhost
```

### 本地开发

#### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件配置数据库和通知

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

## 配置说明

### 数据库
需要PostgreSQL数据库，在 `.env` 中配置:
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/stock_track
```

### 邮件通知
配置QQ邮箱或其他SMTP服务:
```
SMTP_HOST=smtp.qq.com
SMTP_PORT=465
SMTP_USER=your_email@qq.com
SMTP_PASSWORD=your_smtp_password
SMTP_FROM=your_email@qq.com
```

### 微信通知
使用Server酱发送微信通知:
1. 访问 https://sct.ftqq.com/ 获取SendKey
2. 配置:
```
SERVERCHAN_KEY=your_sendkey
```

## API文档

启动后端后访问: http://localhost:8000/docs

## 项目结构

```
stock_track/
├── backend/
│   ├── app/
│   │   ├── api/          # API路由
│   │   ├── core/         # 核心配置
│   │   ├── models/       # 数据库模型
│   │   ├── schemas/      # Pydantic模型
│   │   ├── services/     # 业务服务
│   │   └── main.py       # 应用入口
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/   # React组件
│   │   ├── pages/        # 页面
│   │   ├── services/     # API服务
│   │   ├── stores/       # 状态管理
│   │   └── types/        # TypeScript类型
│   ├── package.json
│   └── Dockerfile
└── docker-compose.yml
```
