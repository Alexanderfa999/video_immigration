# 云服务器部署指南

## 方案一: 自动部署 (推荐)

如果你有服务器SSH密码,可以使用自动部署脚本:

```bash
cd cloud_deployment
bash quick-deploy.sh <你的服务器密码>
```

这个脚本会:
1. ✅ 自动打包项目文件
2. ✅ 上传到云服务器
3. ✅ 解压并安装依赖
4. ✅ 启动Docker服务

---

## 方案二: 手动部署

### 步骤 1: 打包项目

在本地执行:

```bash
cd /Users/qq/Documents/视频搬运app

# 创建部署包
tar -czf deploy-package.tar.gz \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='temp_uploads/*' \
    --exclude='processed_videos/*' \
    --exclude='flutter_app' \
    app/ \
    models/ \
    requirements.txt \
    cloud_deployment/Dockerfile \
    cloud_deployment/docker-compose.yml \
    cloud_deployment/.dockerignore \
    cloud_deployment/deploy.sh
```

### 步骤 2: 上传到服务器

使用以下任一方式上传 `deploy-package.tar.gz`:

**方式A: SCP命令**
```bash
scp deploy-package.tar.gz root@175.178.203.220:/root/
```

**方式B: 使用腾讯云控制台**
1. 登录腾讯云控制台
2. 进入云服务器管理
3. 使用文件上传功能

**方式C: 使用FTP/SFTP工具**
- FileZilla
- Cyberduck
- Transmit

### 步骤 3: 在服务器上部署

SSH登录到服务器:

```bash
ssh root@175.178.203.220
```

然后执行:

```bash
# 创建应用目录
mkdir -p /root/video-app
cd /root/video-app

# 解压文件
tar -xzf /root/deploy-package.tar.gz

# 给部署脚本添加执行权限
chmod +x cloud_deployment/deploy.sh

# 执行部署
bash cloud_deployment/deploy.sh
```

部署脚本会自动:
- ✅ 安装Docker和Docker Compose
- ✅ 安装系统依赖(ffmpeg等)
- ✅ 构建Docker镜像
- ✅ 启动服务
- ✅ 验证部署状态

---

## 方案三: 使用预打包文件

如果你已经创建了部署包,可以直接上传并部署:

```bash
# 在服务器上
cd /root/video-app
tar -xzf deploy-package.tar.gz
bash cloud_deployment/deploy.sh
```

---

## 部署后验证

### 1. 检查服务状态

```bash
cd /root/video-app
docker-compose ps
```

预期输出:
```
NAME                         STATUS        PORTS
video-anti-detection-api     Up (healthy)  0.0.0.0:80->80/tcp
```

### 2. 测试API健康

```bash
curl http://localhost/health
```

预期输出:
```json
{"status":"ok","mode":"sync"}
```

### 3. 查看日志

```bash
# 实时日志
docker-compose logs -f

# 最近100行
docker-compose logs --tail=100
```

---

## 常用管理命令

```bash
# 进入应用目录
cd /root/video-app

# 查看服务状态
docker-compose ps

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 启动服务
docker-compose up -d

# 查看实时日志
docker-compose logs -f

# 重新构建并启动
docker-compose up -d --build

# 清理所有容器和镜像
docker-compose down --rmi all -v
```

---

## 更新部署

当代码有更新时:

```bash
# 1. 在本地重新打包
tar -czf deploy-package.tar.gz ...

# 2. 上传到服务器
scp deploy-package.tar.gz root@175.178.203.220:/root/video-app/

# 3. 在服务器上更新
cd /root/video-app
tar -xzf deploy-package.tar.gz
docker-compose up -d --build
```

---

## 防火墙配置

确保腾讯云安全组已开放 80 端口:

1. 登录腾讯云控制台
2. 进入 "安全组" 管理
3. 添加入站规则:
   - 协议: TCP
   - 端口: 80
   - 源地址: 0.0.0.0/0

---

## 访问地址

部署成功后,可以通过以下地址访问:

- **API基础地址**: http://175.178.203.220
- **健康检查**: http://175.178.203.220/health
- **API文档**: http://175.178.203.220/docs
- **上传接口**: http://175.178.203.220/api/upload

---

## 目录结构

```
/root/video-app/
├── app/                    # 应用代码
├── models/                 # 模型文件
├── cloud_deployment/       # 部署配置
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── deploy.sh
├── temp_uploads/           # 临时上传目录
├── processed_videos/       # 处理后的视频
└── logs/                   # 日志文件
```

---

## 故障排查

### 问题 1: 容器无法启动

```bash
# 查看详细日志
docker-compose logs

# 检查磁盘空间
df -h

# 检查内存
free -h
```

### 问题 2: API无响应

```bash
# 检查容器状态
docker-compose ps

# 重启服务
docker-compose restart

# 查看错误日志
docker-compose logs --tail=50
```

### 问题 3: FFmpeg相关错误

```bash
# 进入容器检查
docker exec -it video-anti-detection-api bash

# 测试FFmpeg
ffmpeg -version
```

---

## 性能优化

### 增加内存限制

编辑 `docker-compose.yml`:

```yaml
services:
  video-api:
    deploy:
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 2G
```

### 日志轮转

日志配置已自动设置:
- 单个日志文件最大: 10MB
- 保留文件数: 3个

---

## 联系支持

如遇到问题:
1. 检查日志: `docker-compose logs`
2. 查看容器状态: `docker-compose ps`
3. 测试健康检查: `curl http://localhost/health`
