#!/bin/bash
# 在云服务器上直接执行此脚本
# 使用方法: sudo bash server-setup.sh

set -e

echo "=========================================="
echo "视频反查重系统 - 云服务器安装脚本"
echo "=========================================="
echo ""

# 配置
APP_DIR="/home/ubuntu/video-app"
PORT=80

# 检查是否以 root 或 sudo 运行
if [ "$EUID" -ne 0 ]; then
    echo "请使用 sudo 运行此脚本: sudo bash server-setup.sh"
    exit 1
fi

echo "步骤 1/9: 更新系统包..."
apt-get update -qq

echo ""
echo "步骤 2/9: 安装基础工具..."
apt-get install -y curl wget git vim net-tools

echo ""
echo "步骤 3/9: 安装 FFmpeg..."
apt-get install -y ffmpeg
ffmpeg -version | head -3

echo ""
echo "步骤 4/9: 安装 Docker..."
if ! command -v docker &> /dev/null; then
    echo "正在安装 Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh

    # 将 ubuntu 用户添加到 docker 组
    usermod -aG docker ubuntu
    echo "Docker 已安装"
else
    echo "Docker 已存在"
fi

docker --version

echo ""
echo "步骤 5/9: 安装 Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    echo "正在安装 Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    echo "Docker Compose 已安装"
else
    echo "Docker Compose 已存在"
fi

docker-compose --version

echo ""
echo "步骤 6/9: 启动 Docker 服务..."
systemctl start docker
systemctl enable docker
systemctl status docker --no-pager | head -5

echo ""
echo "步骤 7/9: 创建应用目录..."
mkdir -p $APP_DIR
cd $APP_DIR
chown -R ubuntu:ubuntu $APP_DIR

echo ""
echo "步骤 8/9: 检查项目文件..."
if [ ! -f "cloud_deployment/docker-compose.yml" ]; then
    echo "⚠️  未找到 docker-compose.yml"
    echo "请先上传 deploy-package.tar.gz 并解压："
    echo "  tar -xzf deploy-package.tar.gz"
    echo ""
    echo "然后重新运行此脚本"
    exit 1
fi

# 创建必要的目录
mkdir -p temp_uploads processed_videos logs
chmod 777 temp_uploads processed_videos logs

echo ""
echo "步骤 9/9: 启动应用服务..."
cd $APP_DIR

# 停止现有容器
docker-compose -f cloud_deployment/docker-compose.yml down 2>/dev/null || true

# 构建和启动
echo "构建 Docker 镜像（这可能需要几分钟）..."
docker-compose -f cloud_deployment/docker-compose.yml build

echo "启动服务..."
docker-compose -f cloud_deployment/docker-compose.yml up -d

echo ""
echo "等待服务启动..."
sleep 10

echo ""
echo "=========================================="
echo "✅ 部署完成!"
echo "=========================================="
echo ""

# 显示容器状态
echo "容器状态:"
docker-compose -f cloud_deployment/docker-compose.yml ps

echo ""
echo "测试 API:"
curl -s http://localhost/health && echo "" || echo "⚠️  API 尚未响应"

echo ""
echo "=========================================="
echo "访问信息:"
echo "  - API 地址: http://175.178.203.220"
echo "  - 健康检查: http://175.178.203.220/health"
echo "  - API 文档: http://175.178.203.220/docs"
echo ""
echo "管理命令:"
echo "  - 查看日志: docker-compose -f $APP_DIR/cloud_deployment/docker-compose.yml logs -f"
echo "  - 重启服务: docker-compose -f $APP_DIR/cloud_deployment/docker-compose.yml restart"
echo "  - 停止服务: docker-compose -f $APP_DIR/cloud_deployment/docker-compose.yml down"
echo "  - 查看状态: docker-compose -f $APP_DIR/cloud_deployment/docker-compose.yml ps"
echo ""
echo "注意: ubuntu 用户需要重新登录才能使用 docker 命令（无需 sudo）"
echo "=========================================="
