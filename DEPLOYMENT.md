# 视频反查重系统 - 部署指南

## 目录

- [快速开始](#快速开始)
- [本地部署](#本地部署)
- [远程服务器部署](#远程服务器部署)
- [生产环境配置](#生产环境配置)
- [常见问题](#常见问题)

---

## 快速开始

### 方式一：一键部署到远程服务器（推荐）

```bash
# 直接部署
./deploy_remote.sh -h 192.168.1.100 -u root

# 使用SSH密钥
./deploy_remote.sh -h example.com -k ~/.ssh/id_rsa

# 自定义部署目录
./deploy_remote.sh -h 10.0.0.1 -d /home/app/video-dedup
```

### 方式二：使用配置文件快速部署

```bash
# 1. 创建服务器配置
cp server_config.example server_config

# 2. 编辑配置文件
vim server_config

# 3. 一键部署
./quick_deploy.sh
```

### 方式三：本地Docker部署

```bash
# 一键启动所有服务
./deploy.sh

# 或手动启动
docker-compose up -d
```

---

## 本地部署

### 前置要求

- Docker 20.10+
- Docker Compose 1.29+
- 可用内存 >= 2GB
- 可用磁盘 >= 10GB

### 步骤

#### 1. 配置环境变量

```bash
cp .env.example .env
vim .env  # 根据需要修改配置
```

#### 2. 启动服务

```bash
# 使用部署脚本
./deploy.sh

# 或直接使用docker-compose
docker-compose up -d
```

#### 3. 验证部署

```bash
# 查看服务状态
docker-compose ps

# 访问API文档
open http://localhost:8000/docs
```

---

## 远程服务器部署

### 前置要求

- 服务器: Ubuntu 18.04+, CentOS 7+
- CPU: 2核+ | 内存: 4GB+ | 磁盘: 20GB+
- SSH访问权限

### 一键部署

```bash
./deploy_remote.sh -h <服务器IP> -u <用户名>
```

**完整参数：**

- `-h, --host`: 服务器地址（必需）
- `-u, --user`: SSH用户名（默认root）
- `-p, --port`: SSH端口（默认22）
- `-k, --key`: SSH私钥路径
- `-d, --dir`: 部署目录（默认/opt/video-dedup）
- `--no-install`: 跳过Docker安装

### 部署过程

脚本自动完成：

1. 测试SSH连接
2. 安装Docker和Docker Compose
3. 上传项目文件
4. 构建Docker镜像
5. 启动所有服务
6. 执行健康检查

### 访问服务

- API服务: http://服务器IP:8000
- API文档: http://服务器IP:8000/docs
- 监控面板: http://服务器IP:5555

---

## 服务管理

### 查看状态

```bash
docker-compose ps
```

### 查看日志

```bash
# 所有日志
docker-compose logs -f

# 指定服务
docker-compose logs -f api
docker-compose logs -f celery-worker
```

### 重启服务

```bash
docker-compose restart
```

### 更新服务

```bash
# 重新部署
./deploy_remote.sh -h <服务器IP>
```

---

## API使用示例

### 上传视频

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard"
```

### 查询状态

```bash
curl "http://localhost:8000/status/任务ID"
```

### 获取策略列表

```bash
curl "http://localhost:8000/strategies"
```

---

## 常见问题

### 1. 端口被占用

修改 docker-compose.yml 中的端口映射

### 2. 内存不足

编辑 .env 减少并发：

```bash
API_WORKERS=2
CELERY_CONCURRENCY=1
```

### 3. 查看错误日志

```bash
docker-compose logs -f api
```

### 4. 重置服务

```bash
docker-compose down -v
docker-compose up -d
```

---

## 技术支持

- API文档: http://localhost:8000/docs
- 监控面板: http://localhost:5555
