# 手动部署命令（按顺序执行）

由于自动化脚本可能遇到问题，这里提供详细的手动部署步骤。

## 方案 1: 使用腾讯云控制台 + 命令行

### 步骤 1: 上传部署包

1. 打开腾讯云控制台
2. 找到你的云服务器 (175.178.203.220)
3. 点击"登录"按钮，打开 Web终端
4. 或者使用文件上传功能，上传 `deploy-package.tar.gz` 到服务器

### 步骤 2: 在服务器上执行以下命令

```bash
# 进入 home 目录
cd /home/ubuntu

# 创建应用目录
mkdir -p video-app
cd video-app

# 如果是通过Web上传的文件，移动到当前目录
# mv /tmp/deploy-package.tar.gz ./

# 解压部署包
tar -xzf deploy-package.tar.gz

# 查看解压后的文件
ls -la

# 安装 Docker (如果未安装)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 重新登录以使 docker 组生效（或者使用 newgrp docker）
newgrp docker

# 安装 FFmpeg
sudo apt-get update
sudo apt-get install -y ffmpeg

# 创建必要的目录
mkdir -p temp_uploads processed_videos logs
chmod 777 temp_uploads processed_videos logs

# 修改 docker-compose.yml 中的端口（如需要）
# nano cloud_deployment/docker-compose.yml

# 构建 Docker 镜像
cd /home/ubuntu/video-app
docker-compose -f cloud_deployment/docker-compose.yml build

# 启动服务
docker-compose -f cloud_deployment/docker-compose.yml up -d

# 查看容器状态
docker-compose -f cloud_deployment/docker-compose.yml ps

# 查看日志
docker-compose -f cloud_deployment/docker-compose.yml logs

# 测试 API
curl http://localhost/health
```

## 方案 2: 使用本地终端 SSH（需要密码）

如果你可以在本地终端输入密码:

```bash
# 从本地上传部署包
scp /Users/qq/Documents/视频搬运app/cloud_deployment/deploy-package.tar.gz ubuntu@175.178.203.220:/home/ubuntu/

# SSH 登录到服务器
ssh ubuntu@175.178.203.220
# 输入密码: Fdxlaq999

# 然后执行方案1中的步骤2命令
```

## 方案 3: 最简化部署（仅核心功能）

如果遇到 Docker 问题，可以直接使用 Python 运行：

```bash
# SSH 登录服务器
ssh ubuntu@175.178.203.220

cd /home/ubuntu/video-app

# 安装 Python 和依赖
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv ffmpeg

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 创建必要目录
mkdir -p temp_uploads processed_videos logs

# 直接运行 API (使用 80 端口需要 sudo)
sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80

# 或者使用普通端口 8000
uvicorn app.api_sync:app --host 0.0.0.0 --port 8000
```

## 验证部署

```bash
# 检查服务是否运行
curl http://localhost/health

# 从外部访问
curl http://175.178.203.220/health

# 查看API文档
# 浏览器打开: http://175.178.203.220/docs
```

## 常见问题解决

### 问题 1: 权限拒绝

```bash
# 如果遇到权限问题，给目录添加权限
sudo chown -R ubuntu:ubuntu /home/ubuntu/video-app
chmod -R 755 /home/ubuntu/video-app
```

### 问题 2: 80 端口被占用

```bash
# 查看占用端口的进程
sudo lsof -i :80

# 停止占用的进程
sudo kill -9 <PID>

# 或者修改为使用 8000 端口
# 编辑 docker-compose.yml，将 "80:80" 改为 "8000:80"
```

### 问题 3: Docker 服务未启动

```bash
# 启动 Docker 服务
sudo systemctl start docker
sudo systemctl enable docker

# 检查 Docker 状态
sudo systemctl status docker
```

### 问题 4: 防火墙阻止

```bash
# Ubuntu UFW 防火墙
sudo ufw allow 80/tcp
sudo ufw status

# 或者完全关闭防火墙（不推荐生产环境）
sudo ufw disable
```

## 重启和管理

```bash
# 重启服务
cd /home/ubuntu/video-app
docker-compose -f cloud_deployment/docker-compose.yml restart

# 停止服务
docker-compose -f cloud_deployment/docker-compose.yml down

# 查看实时日志
docker-compose -f cloud_deployment/docker-compose.yml logs -f

# 清理并重新部署
docker-compose -f cloud_deployment/docker-compose.yml down --rmi all
docker-compose -f cloud_deployment/docker-compose.yml up -d --build
```
