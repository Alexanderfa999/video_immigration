# 云服务器部署指南

## 服务器信息
- **公网IP**: 175.178.203.220
- **内网IP**: 10.1.0.17
- **系统**: Ubuntu Server 24.04 LTS 64bit
- **配置**: 2核CPU / 2GB内存 / 40GB SSD / 3Mbps带宽
- **已安装**: Docker CE

---

## 部署架构

```
Flutter App (Android)
    ↓ (上传视频)
http://175.178.203.220:8000
    ↓
Docker容器：
  - FastAPI后端 (端口8000)
  - Redis (端口6379) - 可选
  - Nginx (端口80/443) - 可选
    ↓
视频处理流水线 (FFmpeg + Python)
    ↓
处理后的视频存储
```

---

## 部署步骤

### 第一步：连接到云服务器

```bash
# 使用SSH连接（需要先设置密钥或密码）
ssh ubuntu@175.178.203.220
```

**注意**: 如果还没有设置SSH密钥，需要在腾讯云控制台先设置。

---

### 第二步：准备部署文件

在本地创建部署包：

```bash
cd "/Users/qq/Documents/视频搬运app"

# 创建部署目录
mkdir -p deploy

# 复制必要文件
cp -r app deploy/
cp -r requirements.txt deploy/
cp Dockerfile deploy/
cp docker-compose.yml deploy/

# 打包
tar -czf video-app-deploy.tar.gz deploy/
```

---

### 第三步：上传到服务器

```bash
# 使用 scp 上传
scp video-app-deploy.tar.gz ubuntu@175.178.203.220:~/

# 或者使用 rsync（更快）
rsync -avz -e ssh video-app-deploy.tar.gz ubuntu@175.178.203.220:~/
```

---

### 第四步：在服务器上部署

SSH 到服务器后执行：

```bash
# 解压部署包
cd ~
tar -xzf video-app-deploy.tar.gz
cd deploy

# 检查 Docker 是否运行
sudo systemctl status docker

# 如果未运行，启动 Docker
sudo systemctl start docker
sudo systemctl enable docker

# 构建并启动容器
sudo docker-compose up -d --build

# 查看日志
sudo docker-compose logs -f
```

---

### 第五步：配置防火墙

```bash
# 开放端口 8000
sudo ufw allow 8000/tcp

# 如果要使用 Nginx (端口80/443)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 查看防火墙状态
sudo ufw status
```

**腾讯云控制台**也需要开放端口：
1. 进入轻量应用服务器控制台
2. 选择实例 → 防火墙
3. 添加规则：允许 TCP:8000

---

### 第六步：测试部署

```bash
# 在服务器上测试
curl http://localhost:8000/health

# 在本地测试
curl http://175.178.203.220:8000/health
```

预期返回：
```json
{"status":"ok","mode":"sync"}
```

---

### 第七步：更新 Flutter 应用配置

修改 `flutter_app/lib/main.dart`:

```dart
// 原来的本地地址
// baseUrl: 'http://10.0.2.2:8000'

// 改为云服务器地址
baseUrl: 'http://175.178.203.220:8000'
```

重新编译APK：
```bash
cd flutter_app
flutter build apk
```

---

## Docker 配置文件

### Dockerfile

创建 `Dockerfile`:

```dockerfile
FROM python:3.11-slim

# 安装 FFmpeg 和系统依赖
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app ./app

# 创建上传目录
RUN mkdir -p /app/temp_uploads

# 暴露端口
EXPOSE 8000

# 设置环境变量
ENV BASE_DIR=/app
ENV UPLOAD_DIR=/app/temp_uploads

# 启动命令
CMD ["uvicorn", "app.api_sync:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./temp_uploads:/app/temp_uploads
      - ./app:/app/app
    environment:
      - BASE_DIR=/app
      - UPLOAD_DIR=/app/temp_uploads
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Redis 服务（可选，如果需要异步处理）
  # redis:
  #   image: redis:7-alpine
  #   ports:
  #     - "6379:6379"
  #   restart: unless-stopped
```

---

## 优化建议

### 1. 使用 Nginx 反向代理

创建 `nginx.conf`:

```nginx
server {
    listen 80;
    server_name 175.178.203.220;

    client_max_body_size 100M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 上传超时设置
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
        proxy_read_timeout 300;
    }

    location /static {
        alias /app/temp_uploads;
        autoindex off;
    }
}
```

添加到 `docker-compose.yml`:

```yaml
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./temp_uploads:/app/temp_uploads:ro
    depends_on:
      - web
    restart: unless-stopped
```

### 2. 添加 HTTPS (使用 Let's Encrypt)

```bash
# 安装 certbot
sudo apt-get install certbot python3-certbot-nginx

# 申请证书（需要域名）
sudo certbot --nginx -d your-domain.com
```

### 3. 设置定时清理

创建清理脚本 `cleanup.sh`:

```bash
#!/bin/bash
# 删除7天前的文件
find /home/ubuntu/deploy/temp_uploads -type f -mtime +7 -delete
```

添加到 crontab:
```bash
# 每天凌晨3点执行清理
0 3 * * * /home/ubuntu/deploy/cleanup.sh
```

### 4. 监控和日志

```bash
# 查看容器日志
sudo docker-compose logs -f web

# 查看容器状态
sudo docker-compose ps

# 查看资源使用
sudo docker stats

# 进入容器
sudo docker-compose exec web bash
```

---

## 常见问题解决

### 问题1: 端口被占用

```bash
# 查看端口占用
sudo lsof -i :8000

# 杀死进程
sudo kill -9 <PID>
```

### 问题2: Docker 权限问题

```bash
# 将当前用户添加到 docker 组
sudo usermod -aG docker $USER

# 重新登录生效
```

### 问题3: 内存不足

```bash
# 查看内存使用
free -h

# 创建 swap 文件（2GB）
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# 永久启用
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### 问题4: FFmpeg 处理慢

修改 `docker-compose.yml`，限制并发处理：

```yaml
environment:
  - MAX_WORKERS=1  # 限制为1个worker
```

---

## 性能优化

### 1. 启用 Redis 缓存

```yaml
services:
  redis:
    image: redis:7-alpine
    command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru
```

### 2. 使用 Gunicorn 多进程

修改 Dockerfile CMD:

```dockerfile
CMD ["gunicorn", "app.api_sync:app", "-w", "2", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### 3. 压缩静态文件

在 nginx.conf 添加:

```nginx
gzip on;
gzip_types application/json video/mp4;
gzip_min_length 1000;
```

---

## 备份策略

### 自动备份脚本

创建 `backup.sh`:

```bash
#!/bin/bash
DATE=$(date +%Y%m%d)
BACKUP_DIR="/home/ubuntu/backups"
mkdir -p $BACKUP_DIR

# 备份上传文件
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz /home/ubuntu/deploy/temp_uploads

# 备份数据库（如果使用）
# docker-compose exec -T db pg_dump -U postgres > $BACKUP_DIR/db_$DATE.sql

# 删除30天前的备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

---

## 监控脚本

创建 `monitor.sh`:

```bash
#!/bin/bash

# 检查服务是否运行
if ! docker-compose ps | grep -q "Up"; then
    echo "Service is down, restarting..."
    docker-compose up -d

    # 发送通知（可选）
    # curl -X POST https://api.telegram.org/bot<token>/sendMessage \
    #   -d chat_id=<chat_id> \
    #   -d text="Video service restarted"
fi

# 检查磁盘空间
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 80 ]; then
    echo "Disk usage high: ${DISK_USAGE}%"
    # 清理临时文件
    find /home/ubuntu/deploy/temp_uploads -type f -mtime +1 -delete
fi
```

添加到 crontab:
```bash
*/5 * * * * /home/ubuntu/deploy/monitor.sh >> /var/log/monitor.log 2>&1
```

---

## 快速部署脚本

创建一键部署脚本 `deploy.sh`:

```bash
#!/bin/bash

# 颜色输出
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}开始部署视频处理系统...${NC}"

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker 未安装${NC}"
    exit 1
fi

# 停止旧容器
echo "停止旧容器..."
sudo docker-compose down

# 拉取最新代码（如果使用 Git）
# git pull origin main

# 构建新镜像
echo "构建 Docker 镜像..."
sudo docker-compose build

# 启动容器
echo "启动容器..."
sudo docker-compose up -d

# 等待服务启动
echo "等待服务启动..."
sleep 10

# 健康检查
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}部署成功！${NC}"
    echo "服务地址: http://175.178.203.220:8000"
else
    echo -e "${RED}部署失败，请检查日志${NC}"
    sudo docker-compose logs
    exit 1
fi
```

---

## 安全建议

1. **修改默认端口**（可选）
2. **设置 API 密钥认证**
3. **限制上传文件大小**
4. **启用 CORS 限制**
5. **定期更新系统和依赖**

```bash
# 更新系统
sudo apt-get update && sudo apt-get upgrade -y

# 更新 Docker 镜像
sudo docker-compose pull
sudo docker-compose up -d
```

---

## 下一步

部署完成后：

1. ✅ 修改 Flutter 应用的服务器地址
2. ✅ 重新编译 APK
3. ✅ 安装到手机测试
4. ✅ 配置域名（可选）
5. ✅ 启用 HTTPS（可选）
6. ✅ 设置监控和告警

---

**部署负责人**: Claude Code
**创建时间**: 2024-11-30
**服务器**: 175.178.203.220
**状态**: 待部署
