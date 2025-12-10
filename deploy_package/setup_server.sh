#!/bin/bash
# 服务器端部署脚本

set -e

echo "========================================="
echo "开始服务器端部署..."
echo "========================================="

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装"
    exit 1
fi

echo "✅ Docker 已安装: $(docker --version)"

# 检查 docker-compose
if ! command -v docker-compose &> /dev/null; then
    echo "📦 安装 docker-compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

echo "✅ docker-compose 已安装: $(docker-compose --version)"

# 创建必要目录
echo "📁 创建目录..."
mkdir -p temp_uploads logs

# 停止旧容器
echo "🛑 停止旧容器..."
sudo docker-compose down 2>/dev/null || true

# 构建新镜像
echo "🔨 构建 Docker 镜像（这可能需要5-10分钟）..."
sudo docker-compose build --no-cache

# 启动服务
echo "🚀 启动服务..."
sudo docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 15

# 健康检查
echo "🏥 执行健康检查..."
max_retries=10
retry_count=0

while [ $retry_count -lt $max_retries ]; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo ""
        echo "========================================="
        echo "✅ 部署成功！"
        echo "========================================="
        echo ""
        echo "📍 服务信息:"
        echo "  - 内网地址: http://localhost:8000"
        echo "  - 公网地址: http://$(curl -s ifconfig.me):8000"
        echo ""
        echo "🔧 管理命令:"
        echo "  sudo docker-compose ps            # 查看状态"
        echo "  sudo docker-compose logs -f       # 查看日志"
        echo "  sudo docker-compose restart       # 重启服务"
        echo "  sudo docker-compose down          # 停止服务"
        echo ""
        exit 0
    fi

    retry_count=$((retry_count + 1))
    echo "  等待中... ($retry_count/$max_retries)"
    sleep 3
done

echo ""
echo "❌ 服务启动失败或超时"
echo "请检查日志: sudo docker-compose logs"
exit 1
