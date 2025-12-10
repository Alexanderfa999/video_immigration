#!/bin/bash
# 快速部署脚本 - 使用密码SSH上传并部署
# 使用方法: bash quick-deploy.sh [服务器密码]

SERVER="175.178.203.220"
USER="root"
REMOTE_DIR="/root/video-app"
PASSWORD="$1"

if [ -z "$PASSWORD" ]; then
    echo "用法: bash quick-deploy.sh <服务器密码>"
    exit 1
fi

echo "========================================="
echo "准备部署文件..."
echo "========================================="

# 回到项目根目录
cd ..

# 创建部署压缩包
echo "打包项目文件..."
tar -czf cloud_deployment/deploy-package.tar.gz \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='temp_uploads/*' \
    --exclude='processed_videos/*' \
    --exclude='logs/*' \
    --exclude='flutter_app' \
    --exclude='cloud_deployment/*.tar.gz' \
    app/ \
    models/ \
    requirements.txt \
    cloud_deployment/Dockerfile \
    cloud_deployment/docker-compose.yml \
    cloud_deployment/.dockerignore \
    cloud_deployment/deploy.sh

echo "压缩包创建完成: cloud_deployment/deploy-package.tar.gz"
echo ""

# 安装 sshpass (如果需要)
if ! command -v sshpass &> /dev/null; then
    echo "正在安装 sshpass..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install hudochenkov/sshpass/sshpass
    else
        sudo apt-get install -y sshpass
    fi
fi

echo "========================================="
echo "上传文件到服务器..."
echo "========================================="

# 使用 sshpass 上传文件
sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no $USER@$SERVER "mkdir -p $REMOTE_DIR"
sshpass -p "$PASSWORD" scp -o StrictHostKeyChecking=no cloud_deployment/deploy-package.tar.gz $USER@$SERVER:$REMOTE_DIR/

echo ""
echo "========================================="
echo "在服务器上解压并部署..."
echo "========================================="

sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no $USER@$SERVER << 'ENDSSH'
cd /root/video-app
echo "解压文件..."
tar -xzf deploy-package.tar.gz
rm deploy-package.tar.gz

echo "设置执行权限..."
chmod +x cloud_deployment/deploy.sh

echo "开始部署..."
bash cloud_deployment/deploy.sh
ENDSSH

echo ""
echo "========================================="
echo "部署完成!"
echo "========================================="
echo ""
echo "访问地址: http://175.178.203.220"
echo "API文档: http://175.178.203.220/docs"
echo ""
