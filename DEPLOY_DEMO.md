# 一键部署演示

## 📦 部署文件清单

系统已包含以下部署文件：

```
视频搬运app/
├── deploy.sh              # 本地Docker部署脚本
├── deploy_remote.sh       # 远程服务器部署脚本 ⭐
├── quick_deploy.sh        # 快速部署脚本（使用配置文件）
├── docker-compose.yml     # Docker编排配置
├── Dockerfile             # Docker镜像定义
├── requirements.txt       # Python依赖
├── .env.example           # 环境变量模板
├── .dockerignore          # Docker忽略文件
├── server_config.example  # 服务器配置模板
├── DEPLOYMENT.md          # 完整部署文档
└── README_DEPLOY.md       # 快速部署指南
```

---

## 🎯 三种部署方式

### 方式1️⃣：远程服务器一键部署（最常用）

**适用场景**：部署到生产服务器

```bash
# 基本用法
./deploy_remote.sh -h 192.168.1.100

# 完整参数
./deploy_remote.sh \
  -h 192.168.1.100 \      # 服务器IP
  -u root \               # SSH用户
  -p 22 \                 # SSH端口
  -k ~/.ssh/id_rsa \      # SSH密钥
  -d /opt/video-dedup     # 部署目录
```

**执行流程**：

```
1. 测试SSH连接 ✓
2. 检查服务器信息（OS/内存/磁盘）✓
3. 自动安装Docker和Docker Compose ✓
4. 打包项目文件 ✓
5. 上传到服务器 ✓
6. 解压并配置 ✓
7. 构建Docker镜像 ✓
8. 启动所有服务 ✓
9. 健康检查 ✓
```

**部署时间**：5-10分钟

---

### 方式2️⃣：配置文件快速部署

**适用场景**：频繁部署到同一服务器

```bash
# 步骤1：创建配置文件
cp server_config.example server_config

# 步骤2：编辑配置
cat > server_config << EOF
SERVER_HOST=192.168.1.100
SERVER_USER=root
SERVER_KEY=~/.ssh/id_rsa
DEPLOY_DIR=/opt/video-dedup
EOF

# 步骤3：一键部署
./quick_deploy.sh
```

**优点**：配置复用，简化命令

---

### 方式3️⃣：本地Docker部署

**适用场景**：本地开发和测试

```bash
# 方法A：使用脚本
./deploy.sh

# 方法B：直接使用docker-compose
docker-compose up -d
```

---

## 🔍 部署示例输出

```
================================================================================
          视频反查重系统 - 远程Docker一键部署脚本
================================================================================

==> 部署配置
  服务器: root@192.168.1.100:22
  部署目录: /opt/video-dedup

==> 测试SSH连接...
[SUCCESS] SSH连接正常

==> 检查服务器信息...
[INFO] 系统: Ubuntu 20.04.3 LTS
[INFO] 内存: 8.0Gi
[INFO] 可用磁盘: 45G

==> 检查并安装Docker...
[SUCCESS] Docker已安装
[SUCCESS] Docker Compose已安装

==> 打包项目文件...
[SUCCESS] 项目打包完成

==> 上传项目到服务器...
[SUCCESS] 上传完成

==> 解压并配置项目...
[SUCCESS] 环境配置完成

==> 停止旧容器（如果存在）...

==> 构建Docker镜像（可能需要几分钟）...
[SUCCESS] 镜像构建完成

==> 启动服务...
[SUCCESS] 服务已启动

==> 等待服务启动...

==> 执行健康检查...
[INFO] 等待服务就绪... (1/15)
[INFO] 等待服务就绪... (2/15)
[SUCCESS] API服务运行正常

==> 服务状态
NAME                    STATUS    PORTS
video-dedup-api         Up        0.0.0.0:8000->8000/tcp
video-dedup-redis       Up        6379/tcp
video-dedup-celery      Up
video-dedup-flower      Up        0.0.0.0:5555->5555/tcp

================================================================================
部署完成！
================================================================================

访问地址:
  API服务: http://192.168.1.100:8000
  API文档: http://192.168.1.100:8000/docs
  监控面板: http://192.168.1.100:5555

常用管理命令:
  查看日志:
    ssh root@192.168.1.100 'cd /opt/video-dedup && docker-compose logs -f'

  重启服务:
    ssh root@192.168.1.100 'cd /opt/video-dedup && docker-compose restart'

  更新代码并重启:
    ./deploy_remote.sh -h 192.168.1.100

================================================================================
```

---

## 📊 服务架构

部署后的服务架构：

```
┌─────────────────────────────────────────────┐
│         Nginx (可选)                         │
│         反向代理 + SSL                        │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│         API Service (FastAPI)               │
│         端口: 8000                           │
│         工作进程: 4                          │
└──────────────────┬──────────────────────────┘
                   │
        ┌──────────┼──────────┐
        │                     │
┌───────▼────────┐   ┌────────▼────────┐
│  Redis         │   │  Celery Worker  │
│  端口: 6379    │   │  并发: 2        │
│  (内部)        │   │                 │
└────────────────┘   └─────────────────┘
        │                     │
        └──────────┬──────────┘
                   │
        ┌──────────▼──────────┐
        │  Flower Monitor     │
        │  端口: 5555         │
        └─────────────────────┘
```

---

## 🧪 验证部署

### 1. 检查服务状态

```bash
# 本地
docker-compose ps

# 远程
ssh user@server "cd /opt/video-dedup && docker-compose ps"
```

期望输出：所有服务状态为 `Up`

### 2. 测试API

```bash
# 获取策略列表
curl http://服务器IP:8000/strategies

# 上传测试视频
curl -X POST "http://服务器IP:8000/upload" \
  -F "file=@test.mp4" \
  -F "strategy=douyin_standard"
```

### 3. 访问监控面板

浏览器打开：`http://服务器IP:5555`

---

## 🔧 管理操作

### 查看日志

```bash
# 所有服务
docker-compose logs -f

# API服务
docker-compose logs -f api

# Worker服务
docker-compose logs -f celery-worker

# 最近100行
docker-compose logs --tail=100 api
```

### 重启服务

```bash
# 重启所有
docker-compose restart

# 重启指定服务
docker-compose restart api
```

### 更新服务

```bash
# 本地更新
git pull
docker-compose build --no-cache
docker-compose up -d

# 远程更新（重新部署）
./deploy_remote.sh -h 服务器IP
```

### 停止服务

```bash
# 停止
docker-compose down

# 停止并删除数据
docker-compose down -v
```

---

## 🌟 生产环境优化

### 1. 配置Nginx反向代理

```bash
# 在服务器上安装Nginx
apt-get install nginx

# 创建配置文件
cat > /etc/nginx/sites-available/video-dedup << 'EOF'
server {
    listen 80;
    server_name your-domain.com;
    client_max_body_size 500M;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

# 启用站点
ln -s /etc/nginx/sites-available/video-dedup /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```

### 2. 配置SSL证书

```bash
# 安装certbot
apt-get install certbot python3-certbot-nginx

# 获取证书
certbot --nginx -d your-domain.com
```

### 3. 性能调优

编辑 `.env` 文件：

```bash
# 增加工作进程
API_WORKERS=8

# 增加Celery并发
CELERY_CONCURRENCY=4

# 调整日志级别
LOG_LEVEL=WARNING
```

---

## ❓ 常见问题

### Q1: Docker安装失败

```bash
# 手动安装
curl -fsSL https://get.docker.com | sh

# 使用国内镜像
curl -fsSL https://get.docker.com | sh -s docker --mirror Aliyun
```

### Q2: 端口冲突

修改 `docker-compose.yml`：

```yaml
services:
  api:
    ports:
      - "8080:8000"  # 改为8080
```

### Q3: 内存不足

减少并发配置：

```bash
API_WORKERS=2
CELERY_CONCURRENCY=1
```

### Q4: 连接超时

增加SSH超时时间：

```bash
./deploy_remote.sh -h IP -o ConnectTimeout=30
```

---

## 📈 监控指标

访问 Flower 面板可查看：

- ✅ 任务执行数量
- ✅ 任务成功/失败率
- ✅ Worker状态
- ✅ 任务队列长度
- ✅ 平均处理时间

---

## 🎓 总结

**最简单的部署方式**：

```bash
# 1. 克隆项目
git clone <repository>
cd video-dedup

# 2. 执行部署
./deploy_remote.sh -h 你的服务器IP

# 3. 等待完成（5-10分钟）

# 4. 访问服务
open http://你的服务器IP:8000/docs
```

**就是这么简单！** 🎉
