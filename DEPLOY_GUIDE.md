# 云服务器部署指南

## 准备工作

### 本地准备的文件
- `stock_track_all_images.tar.gz` (422MB) - Docker 镜像文件
- `docker-compose.yml` - Docker Compose 配置
- `.env` - 环境变量配置（需要创建）

### 云服务器要求
- 操作系统：Linux (Ubuntu/Debian/CentOS)
- 已安装：Docker 和 Docker Compose
- 开放端口：80 (HTTP), 8000 (API), 5432 (PostgreSQL，可选)

---

## 步骤 1：传输文件到云服务器

### 1.1 传输 Docker 镜像
```bash
# 在本地执行（替换 user@your-server 为实际服务器地址）
scp stock_track_all_images.tar.gz user@your-server:/tmp/
```

### 1.2 传输项目文件
```bash
# 创建部署目录结构
mkdir -p stock_track_deploy
cp docker-compose.yml stock_track_deploy/

# 传输到服务器
scp -r stock_track_deploy user@your-server:~/
```

---

## 步骤 2：在云服务器上安装 Docker（如果未安装）

登录云服务器后执行：

```bash
# 更新包索引
sudo apt-get update

# 安装依赖
sudo apt-get install -y apt-transport-https ca-certificates curl gnupg lsb-release

# 添加 Docker 官方 GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# 添加 Docker 仓库
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安装 Docker
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 启动 Docker 服务
sudo systemctl start docker
sudo systemctl enable docker

# 添加当前用户到 docker 组（可选，避免使用 sudo）
sudo usermod -aG docker $USER
newgrp docker
```

---

## 步骤 3：导入 Docker 镜像

```bash
# 解压镜像文件
cd /tmp
gunzip stock_track_all_images.tar.gz

# 导入镜像
sudo docker load -i stock_track_all_images.tar

# 验证镜像已导入
sudo docker images
# 应该看到：
# - stock_track_frontend:latest
# - stock_track_backend:latest
# - postgres:15-alpine

# 清理临时文件
rm stock_track_all_images.tar
```

---

## 步骤 4：创建环境变量文件

```bash
cd ~/stock_track_deploy

# 创建 .env 文件
cat > .env << 'EOF'
# 邮件配置
SMTP_HOST=smtp.163.com
SMTP_PORT=465
SMTP_USER=clxman@163.com
SMTP_PASSWORD=RFcKrZ4GWmyHppc4
SMTP_FROM=clxman@163.com

# Server酱配置 (微信通知)
SERVERCHAN_KEY=SCT305734T79uPHK7x021CQZ3LppZa6UsJ
EOF

# 修改权限，保护敏感信息
chmod 600 .env
```

---

## 步骤 5：修改 docker-compose.yml（重要！）

由于镜像已经构建好，需要修改 `docker-compose.yml`：

```bash
cd ~/stock_track_deploy

# 备份原文件
cp docker-compose.yml docker-compose.yml.backup

# 创建生产环境配置
cat > docker-compose.yml << 'EOF'
services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: stock_track
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped

  backend:
    image: stock_track_backend:latest
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@db:5432/stock_track
      SMTP_HOST: ${SMTP_HOST:-smtp.qq.com}
      SMTP_PORT: ${SMTP_PORT:-465}
      SMTP_USER: ${SMTP_USER:-}
      SMTP_PASSWORD: ${SMTP_PASSWORD:-}
      SMTP_FROM: ${SMTP_FROM:-}
      SERVERCHAN_KEY: ${SERVERCHAN_KEY:-}
    depends_on:
      - db
    ports:
      - "8000:8000"
    restart: unless-stopped

  frontend:
    image: stock_track_frontend:latest
    depends_on:
      - backend
    ports:
      - "80:80"
    restart: unless-stopped

volumes:
  postgres_data:
EOF
```

**关键变化**：
- `build: ./backend` → `image: stock_track_backend:latest`
- `build: ./frontend` → `image: stock_track_frontend:latest`
- 添加了 `restart: unless-stopped` 确保服务自动重启

---

## 步骤 6：启动服务

```bash
cd ~/stock_track_deploy

# 启动所有服务（后台运行）
sudo docker-compose up -d

# 查看服务状态
sudo docker-compose ps

# 查看日志
sudo docker-compose logs -f

# 如果某个服务有问题，查看具体日志
sudo docker-compose logs backend
sudo docker-compose logs frontend
sudo docker-compose logs db
```

---

## 步骤 7：验证部署

### 7.1 检查服务状态
```bash
# 检查所有容器是否运行
sudo docker-compose ps

# 应该看到 3 个容器都是 Up 状态
```

### 7.2 测试 API
```bash
# 测试后端 API
curl http://localhost:8000/docs

# 从外部访问（替换为你的服务器 IP）
curl http://your-server-ip:8000/docs
```

### 7.3 访问前端
在浏览器中访问：
- `http://your-server-ip` - 前端页面
- `http://your-server-ip:8000/docs` - API 文档

---

## 常用管理命令

### 查看日志
```bash
# 查看所有日志
sudo docker-compose logs -f

# 查看特定服务日志
sudo docker-compose logs -f backend

# 查看最近 100 行日志
sudo docker-compose logs --tail=100
```

### 重启服务
```bash
# 重启所有服务
sudo docker-compose restart

# 重启特定服务
sudo docker-compose restart backend
```

### 停止服务
```bash
# 停止所有服务
sudo docker-compose stop

# 停止并删除容器（数据会保留）
sudo docker-compose down

# 停止并删除容器和数据卷（谨慎使用！）
sudo docker-compose down -v
```

### 更新服务
```bash
# 如果有新的镜像
sudo docker load -i new_images.tar

# 重新创建容器
sudo docker-compose up -d --force-recreate
```

---

## 故障排查

### 问题 1：端口被占用
```bash
# 查看端口占用
sudo netstat -tulpn | grep -E ':(80|8000|5432)'

# 修改 docker-compose.yml 中的端口映射，例如：
# ports:
#   - "8080:80"  # 改用 8080 端口
```

### 问题 2：数据库连接失败
```bash
# 检查数据库容器日志
sudo docker-compose logs db

# 进入数据库容器
sudo docker-compose exec db psql -U postgres -d stock_track

# 检查网络连接
sudo docker-compose exec backend ping db
```

### 问题 3：容器无法启动
```bash
# 查看详细错误信息
sudo docker-compose logs <service_name>

# 检查镜像是否正确导入
sudo docker images
```

---

## 安全建议

1. **修改默认密码**：修改 docker-compose.yml 中的 PostgreSQL 密码
2. **配置防火墙**：只开放必要的端口（80, 443）
3. **使用 HTTPS**：配置 SSL 证书（可使用 Let's Encrypt）
4. **定期备份**：备份 PostgreSQL 数据卷
5. **保护 .env 文件**：确保 .env 文件权限为 600

### 配置防火墙示例（UFW）
```bash
# 允许 HTTP 和 HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 如果需要 SSH
sudo ufw allow 22/tcp

# 启用防火墙
sudo ufw enable
```

---

## 数据备份

### 备份数据库
```bash
# 导出数据库
sudo docker-compose exec db pg_dump -U postgres stock_track > backup_$(date +%Y%m%d).sql

# 导入数据库
sudo docker-compose exec -T db psql -U postgres stock_track < backup_20251221.sql
```

### 备份数据卷
```bash
# 创建数据卷备份
sudo docker run --rm \
  -v stock_track_postgres_data:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/postgres_data_backup.tar.gz -C /data .
```

---

## 监控和维护

### 查看资源使用情况
```bash
# 查看容器资源使用
sudo docker stats

# 查看磁盘使用
sudo docker system df
```

### 清理未使用的资源
```bash
# 清理未使用的镜像和容器
sudo docker system prune -a

# 清理未使用的数据卷（谨慎使用！）
sudo docker volume prune
```

---

## 完成！

现在你的股票跟踪系统已经成功部署在云服务器上了。

访问：
- 前端：`http://your-server-ip`
- API 文档：`http://your-server-ip:8000/docs`
