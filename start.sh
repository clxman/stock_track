#!/bin/bash

# 股票K线跟踪系统启动脚本

echo "=== 股票K线跟踪系统 ==="
echo ""

# 检查PostgreSQL
echo "检查数据库..."
if ! pg_isready -h localhost -p 5432 >/dev/null 2>&1; then
    echo "⚠️  PostgreSQL未运行，请先启动PostgreSQL"
    echo "   提示: sudo systemctl start postgresql"
    echo ""
fi

# 启动后端
echo "启动后端服务..."
cd backend
source venv/bin/activate 2>/dev/null || true
uvicorn app.main:app --reload --host 0.0.0.0 --port 5100 &
BACKEND_PID=$!
echo "✓ 后端服务已启动 (PID: $BACKEND_PID)"
echo "  API地址: http://localhost:5100"
echo "  API文档: http://localhost:5100/docs"
echo ""

# 等待后端启动
sleep 3

# 启动前端
echo "启动前端服务..."
cd ../frontend
npm run dev -- --port 5101 &
FRONTEND_PID=$!
echo "✓ 前端服务已启动 (PID: $FRONTEND_PID)"
echo "  访问地址: http://localhost:5101"
echo ""

echo "=== 服务已启动 ==="
echo ""
echo "按 Ctrl+C 停止所有服务"
echo ""

# 等待中断信号
trap "echo ''; echo '停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM

# 保持脚本运行
wait
