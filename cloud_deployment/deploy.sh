#!/bin/bash
# 云服务器完整部署脚本
# 使用方法: bash deploy.sh

set -e  # 遇到错误立即退出

echo "========================================="
echo "视频反查重系统 - 云服务器部署脚本"
echo "========================================="
echo ""

# 配置变量
APP_DIR="/root/video-app"
PORT=80

echo "步骤 1/8: 检查系统环境..."
echo "-----------------------------------"
uname -a
echo ""

echo "步骤 2/8: 安装系统依赖..."
echo "-----------------------------------"
# 更新包管理器
apt-get update

# 安装必要的系统工具
apt-get install -y curl wget git vim

# 检查 Docker 是否已安装
if ! command -v docker &> /dev/null; then
    echo "安装 Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
else
    echo "Docker 已安装: $(docker --version)"
fi

# 检查 Docker Compose 是否已安装
if ! command -v docker-compose &> /dev/null; then
    echo "安装 Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
else
    echo "Docker Compose 已安装: $(docker-compose --version)"
fi

# 启动 Docker 服务
systemctl start docker
systemctl enable docker

echo ""
echo "步骤 3/8: 创建应用目录..."
echo "-----------------------------------"
mkdir -p $APP_DIR
cd $APP_DIR

echo ""
echo "步骤 4/8: 停止现有服务..."
echo "-----------------------------------"
# 停止并删除现有容器
docker-compose down 2>/dev/null || true
docker stop $(docker ps -aq) 2>/dev/null || true

echo ""
echo "步骤 5/8: 检查项目文件..."
echo "-----------------------------------"
if [ ! -f "docker-compose.yml" ]; then
    echo "错误: 未找到 docker-compose.yml"
    echo "请确保已上传完整的项目文件到 $APP_DIR"
    exit 1
fi

if [ ! -f "Dockerfile" ]; then
    echo "错误: 未找到 Dockerfile"
    exit 1
fi

if [ ! -d "app" ]; then
    echo "错误: 未找到 app 目录"
    exit 1
fi

echo "项目文件检查通过"
ls -lh

echo ""
echo "步骤 6/8: 创建必要的目录..."
echo "-----------------------------------"
mkdir -p temp_uploads processed_videos logs
chmod 777 temp_uploads processed_videos logs

echo ""
echo "步骤 7/8: 构建和启动 Docker 服务..."
echo "-----------------------------------"
echo "这可能需要几分钟,请耐心等待..."

# 使用国内镜像源加速
export DOCKER_BUILDKIT=1

# 构建镜像
docker-compose build --no-cache

# 启动服务
docker-compose up -d

echo ""
echo "步骤 8/8: 验证部署..."
echo "-----------------------------------"
sleep 5

# 检查容器状态
echo "容器状态:"
docker-compose ps

echo ""
echo "容器日志 (最后20行):"
docker-compose logs --tail=20

echo ""
echo "检查 API 健康状态..."
sleep 3
curl -s http://localhost/health || echo "API 尚未完全启动,请稍后再试"

echo ""
echo "========================================="
echo "部署完成!"
echo "========================================="
echo ""
echo "访问信息:"
echo "  - API 地址: http://175.178.203.220"
echo "  - 健康检查: http://175.178.203.220/health"
echo "  - API 文档: http://175.178.203.220/docs"
echo ""
echo "管理命令:"
echo "  - 查看日志: docker-compose logs -f"
echo "  - 重启服务: docker-compose restart"
echo "  - 停止服务: docker-compose down"
echo "  - 查看状态: docker-compose ps"
echo ""
echo "注意事项:"
echo "  - 确保防火墙已开放 80 端口"
echo "  - 首次启动可能需要下载大量依赖,请耐心等待"
echo "  - 日志文件位置: $APP_DIR/logs/"
echo ""
