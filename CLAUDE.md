# CLAUDE.md

本文件为 Claude Code (claude.ai/code) 在此代码仓库中工作时提供指导。

## 项目概述

股票K线跟踪系统，支持A股和港股的标记、时间线和价格监控功能。系统使用 FastAPI 异步后端 + PostgreSQL，React TypeScript 前端，以及 AKShare 获取中国股票数据。

## 开发命令

### 本地开发

**后端** (Python 3.11+):
```bash
cd backend
source venv/bin/activate  # 必须 - 始终使用虚拟环境
uvicorn app.main:app --reload --host 0.0.0.0 --port 5100
```

**前端** (Node.js):
```bash
cd frontend
npm run dev -- --port 5101
```

**快速启动脚本** (同时运行前后端):
```bash
./start.sh  # 后端启动在 5100，前端启动在 5101
```

### Docker

**构建镜像**:
```bash
docker-compose build
```

**运行容器**:
```bash
docker-compose up -d
```

**导出镜像用于部署**:
```bash
docker save stock_track-frontend:latest -o frontend.tar
docker save stock_track-backend:latest -o backend.tar
```

### 测试

**后端测试**:
```bash
cd backend
source venv/bin/activate
python test_schema.py        # 测试 Pydantic schemas
python test_detailed.py      # 详细的 schema 验证
python test_imports.py       # 导入验证
```

**前端构建**:
```bash
cd frontend
npm run build  # 必须通过 TypeScript 检查
```

## 架构设计

### 后端结构

**入口点**: `backend/app/main.py`
- FastAPI 应用，使用 lifespan 上下文管理器
- 启动时初始化数据库表
- 启动 APScheduler 进行价格监控
- 重要：设置 `NEST_ASYNCIO_ENABLED=0` 防止与 AKShare 的事件循环冲突

**数据库层**: `backend/app/core/database.py`
- SQLAlchemy 2.0 异步引擎，使用 AsyncPG 驱动
- 全局使用 `AsyncSession`（从不使用同步会话）
- 数据库模型在 `app/models/models.py`，使用 `Mapped` 注解

**API 路由**: `backend/app/api/`
- `stocks.py` - 股票 CRUD，K线数据（包含当天实时数据）
- `markers.py` - 买入/卖出/感悟标记，支持 PUT 部分更新
- `alerts.py` - 价格监控提醒
- `timeline.py` - 聚合时间线，支持 Markdown 导出

**服务层**: `backend/app/services/`
- `stock_data.py` - AKShare 集成，使用子进程隔离
- `notification_service.py` - 邮件（SMTP）和微信（Server酱）通知

**定时任务**: `backend/app/core/scheduler.py`
- APScheduler，可配置间隔时间（`CHECK_INTERVAL_MINUTES`）
- 只检查 `is_active=True` 且 `is_triggered=False` 的提醒
- 使用子进程隔离获取实时价格

**关键模式 - AKShare 事件循环隔离**:
AKShare 内部使用 nest_asyncio，会与 uvloop 冲突。所有 AKShare 调用必须隔离：
```python
# 在 app/scripts/ 中创建子进程脚本
# 从服务层通过 subprocess.run() 调用
# 在异步上下文中用 asyncio.to_thread() 包装
result = subprocess.run([sys.executable, script_path, args...])
```

### 前端结构

**入口**: `frontend/src/main.tsx` → `App.tsx`
- Ant Design UI 框架
- React Router 路由导航
- Zustand 状态管理（`stores/stockStore.ts`）

**页面**: `frontend/src/pages/`
- `StockPage.tsx` - 主K线图及标记列表
- `TimelinePage.tsx` - 时间线视图，带筛选功能
- `AlertsPage.tsx` - 价格监控管理

**组件**: `frontend/src/components/`
- `KlineChart.tsx` - ECharts K线图，标记显示为圆点+虚线
- `MarkerForm.tsx` - 创建/编辑标记（区分创建和编辑模式）
- `StockSearch.tsx` - 股票搜索，集成 AKShare

**关键模式 - Markdown 渲染**:
所有 `reason` 字段使用 react-markdown 渲染，显示在灰色背景框中。

### 数据流

**K线数据**:
1. 前端调用 `/api/stocks/{id}/kline`
2. 后端从 AKShare 获取历史数据（默认5年）
3. 如果查询包含今天，追加实时数据作为估算K线
4. 实时价格通过隔离的子进程获取

**标记更新**:
- 创建：请求体包含 `stock_id`
- 更新：不包含 `stock_id`，通过 URL 路径中的 marker ID 识别
- Schema 使用 `Union[DateType, None]` 避免 Pydantic 名称冲突

**价格监控**:
- 定时器每 N 分钟检查活跃提醒
- 通过子进程隔离获取实时价格
- 通过 SMTP 或 Server酱发送通知
- 设置 `is_triggered=True` 和 `triggered_at` 时间戳
- 已触发的提醒会从后续检查中排除

## 关键实现细节

### Pydantic Schema 日期字段

永远不要使用 `from datetime import date` 然后在 schema 中写 `date: date`。这会导致名称冲突，Pydantic 会将其识别为 `NoneType`：

```python
# 错误 - 会导致验证错误
from datetime import date
class MySchema(BaseModel):
    date: Optional[date] = None  # Pydantic 识别为 NoneType！

# 正确 - 使用别名
from datetime import date as DateType
class MySchema(BaseModel):
    date: Optional[DateType] = None
```

### K线图标记

标记显示为彩色圆点，带虚线连接线：
- 买入：绿色圆点在价格下方，虚线向上连接
- 卖出：红色圆点在价格上方，虚线向下连接
- 感悟：蓝色圆点在最高价上方，虚线向下连接
- 偏移量计算为价格范围的 8%

### 环境变量

**后端** (backend/ 下的 `.env`):
- `DATABASE_URL` - PostgreSQL 异步连接字符串
- `SMTP_*` - 邮件通知配置（QQ邮箱或其他）
- `SERVERCHAN_KEY` - 微信通知，通过 Server酱
- `CHECK_INTERVAL_MINUTES` - 价格监控频率（默认30分钟）

**Docker** (根目录下的 `.env`):
- 相同的变量，通过 docker-compose 的 `${VAR:-default}` 语法加载

### 端口配置

**本地开发**:
- 后端: 5100
- 前端: 5101

**Docker**:
- 后端: 8000
- 前端: 80
- PostgreSQL: 5432

## 常见开发模式

### 添加新的 API 端点

1. 在 `app/schemas/schemas.py` 中定义 Pydantic schemas（注意日期字段命名！）
2. 在 `app/api/` 中创建路由，使用 async def，通过 `Depends(get_db)` 获取数据库
3. 在 `app/main.py` 中注册路由
4. 在前端 `services/api.ts` 中添加 API 调用
5. 如需要，更新 Zustand store

### 修改 K线图

图表使用 echarts-for-react。配置在 `KlineChart.tsx` 中：
- `markPoint` 用于标记点
- `markLine` 用于连接线
- 数据格式: `[开盘, 收盘, 最低, 最高]`（注意收盘在最低之前！）
- 始终在 tooltip formatter 中添加调试日志进行测试

### 数据库迁移

未使用迁移工具。Schema 变更需要：
1. 更新 `app/models/models.py` 中的模型
2. 删除并重建表（启动时 lifespan 会处理）
3. 或在 PostgreSQL 中手动 ALTER 表

### TypeScript 编译

前端 Dockerfile 运行 `npm run build`。任何 TypeScript 错误都会导致构建失败。常见修复：
- 移除未使用的导入
- 移除未使用的变量
- 确保所有类型在 `types/index.ts` 中定义

## 调试技巧

**后端验证错误**: 查看 `backend/app/main.py` 中的验证错误处理器，有详细日志

**AKShare 失败**: 实时价格返回 None 可能是因为：
- 市场休市
- 代码格式不正确（A股：6位数字，港股：5位数字补零）
- 网络问题

**K线缺少今天**: 检查日志中实时价格获取是否成功

**Docker 构建失败**: 通常是前端 TypeScript 错误。先在本地运行 `npm run build`

## 数据源说明

**AKShare 数据源优先级**:
1. A股：腾讯数据源（stock_zh_a_hist_tx）- 需要添加 sh/sz 前缀
2. A股备用：东方财富（stock_zh_a_hist）
3. 港股：stock_hk_daily - 返回全部历史，需手动过滤日期

**实时价格获取**:
- A股：stock_zh_a_spot_em
- 港股：stock_hk_spot_em
- 必须通过 `app/scripts/get_price.py` 子进程隔离调用

## 已知问题和解决方案

**问题1**: Pydantic 验证错误 "Input should be None"
- 原因：date 字段命名冲突
- 解决：使用 `from datetime import date as DateType`

**问题2**: 价格监控不触发
- 检查：is_active=True, is_triggered=False
- 检查：实时价格获取是否成功（查看日志）
- 检查：CHECK_INTERVAL_MINUTES 环境变量

**问题3**: K线数据缺失
- AKShare 有时会因网络问题失败，重试2次
- 查看后端日志中的错误信息

**问题4**: Docker 前端容器启动失败
- 通常是 TypeScript 编译错误
- 检查所有 .tsx 文件中未使用的导入和变量
