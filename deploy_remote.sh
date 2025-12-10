#!/bin/bash
################################################################################
# 视频反查重系统 - 远程Docker一键部署脚本
# 支持通过SSH部署到任意Linux服务器
################################################################################

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_step() { echo -e "${CYAN}==>${NC} $1"; }

show_banner() {
    cat << 'BANNER'
================================================================================
          视频反查重系统 - 远程Docker一键部署脚本
================================================================================
BANNER
    echo ""
}

show_help() {
    cat << 'HELP'
用法: ./deploy_remote.sh -h HOST [选项]

必需参数:
  -h, --host HOST          目标服务器地址

可选参数:
  -u, --user USER          SSH用户名 [默认: root]
  -p, --port PORT          SSH端口 [默认: 22]
  -k, --key FILE           SSH私钥路径
  -d, --dir DIR            部署目录 [默认: /opt/video-dedup]
  --no-install             跳过Docker安装（服务器已有Docker）
  --help                   显示帮助信息

示例:
  # 基本部署
  ./deploy_remote.sh -h 192.168.1.100

  # 使用SSH密钥
  ./deploy_remote.sh -h example.com -k ~/.ssh/id_rsa

  # 指定用户和目录
  ./deploy_remote.sh -h 10.0.0.1 -u ubuntu -d /home/ubuntu/app

HELP
}

# 默认配置
SERVER_HOST=""
SERVER_USER="root"
SERVER_PORT="22"
SERVER_KEY=""
DEPLOY_DIR="/opt/video-dedup"
SKIP_DOCKER_INSTALL=0

# 解析参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--host)
            SERVER_HOST="$2"
            shift 2
            ;;
        -u|--user)
            SERVER_USER="$2"
            shift 2
            ;;
        -p|--port)
            SERVER_PORT="$2"
            shift 2
            ;;
        -k|--key)
            SERVER_KEY="$2"
            shift 2
            ;;
        -d|--dir)
            DEPLOY_DIR="$2"
            shift 2
            ;;
        --no-install)
            SKIP_DOCKER_INSTALL=1
            shift
            ;;
        --help)
            show_help
            exit 0
            ;;
        *)
            print_error "未知选项: $1"
            show_help
            exit 1
            ;;
    esac
done

# 验证必需参数
if [ -z "$SERVER_HOST" ]; then
    print_error "必须指定服务器地址 (-h 或 --host)"
    echo ""
    show_help
    exit 1
fi

# 构建SSH命令
SSH_CMD="ssh -p $SERVER_PORT"
[ -n "$SERVER_KEY" ] && SSH_CMD="$SSH_CMD -i $SERVER_KEY"
SSH_CMD="$SSH_CMD -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_HOST"

SCP_CMD="scp -P $SERVER_PORT"
[ -n "$SERVER_KEY" ] && SCP_CMD="$SCP_CMD -i $SERVER_KEY"
SCP_CMD="$SCP_CMD -o StrictHostKeyChecking=no"

show_banner

print_step "部署配置"
echo "  服务器: $SERVER_USER@$SERVER_HOST:$SERVER_PORT"
echo "  部署目录: $DEPLOY_DIR"
echo ""

# 1. 测试SSH连接
print_step "测试SSH连接..."
if ! $SSH_CMD "echo '连接成功'" > /dev/null 2>&1; then
    print_error "无法连接到服务器 $SERVER_HOST"
    print_info "请检查服务器地址、端口、用户名和SSH密钥"
    exit 1
fi
print_success "SSH连接正常"

# 2. 检查服务器信息
print_step "检查服务器信息..."
OS_INFO=$($SSH_CMD "cat /etc/os-release 2>/dev/null | grep PRETTY_NAME | cut -d'\"' -f2 || echo 'Unknown'")
MEMORY=$($SSH_CMD "free -h | awk '/^Mem:/{print \$2}'")
DISK=$($SSH_CMD "df -h / | awk 'NR==2{print \$4}'")
print_info "系统: $OS_INFO"
print_info "内存: $MEMORY"
print_info "可用磁盘: $DISK"

# 3. 安装Docker（如果需要）
if [ $SKIP_DOCKER_INSTALL -eq 0 ]; then
    print_step "检查并安装Docker..."
    
    if ! $SSH_CMD "command -v docker &> /dev/null"; then
        print_warning "Docker未安装，正在安装..."
        
        $SSH_CMD "bash -s" << 'DOCKER_INSTALL'
set -e
# 使用官方安装脚本
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
rm get-docker.sh

# 启动Docker
systemctl start docker
systemctl enable docker

echo "Docker安装完成"
DOCKER_INSTALL
        
        print_success "Docker安装完成"
    else
        print_success "Docker已安装"
    fi
    
    # 安装docker-compose
    if ! $SSH_CMD "command -v docker-compose &> /dev/null"; then
        print_info "安装Docker Compose..."
        
        $SSH_CMD "bash -s" << 'COMPOSE_INSTALL'
set -e
# 获取最新版本
COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep 'tag_name' | cut -d\" -f4)
# 下载并安装
curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose
# 创建软链接
ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose
echo "Docker Compose安装完成"
COMPOSE_INSTALL
        
        print_success "Docker Compose安装完成"
    else
        print_success "Docker Compose已安装"
    fi
else
    print_info "跳过Docker安装检查"
fi

# 4. 打包项目
print_step "打包项目文件..."
TEMP_DIR=$(mktemp -d)
ARCHIVE_NAME="video-dedup-deploy.tar.gz"

# 排除不需要的文件
tar -czf "$TEMP_DIR/$ARCHIVE_NAME" \
    --exclude='venv' \
    --exclude='temp_uploads' \
    --exclude='logs' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='.DS_Store' \
    --exclude='*.log' \
    -C "$(dirname "$(pwd)")" \
    "$(basename "$(pwd)")"

print_success "项目打包完成"

# 5. 上传到服务器
print_step "上传项目到服务器..."
$SSH_CMD "mkdir -p $DEPLOY_DIR"
$SCP_CMD "$TEMP_DIR/$ARCHIVE_NAME" "$SERVER_USER@$SERVER_HOST:$DEPLOY_DIR/"
print_success "上传完成"

# 6. 解压并部署
print_step "解压并配置项目..."
$SSH_CMD "cd $DEPLOY_DIR && tar -xzf $ARCHIVE_NAME --strip-components=1 && rm $ARCHIVE_NAME"

# 7. 创建.env配置
print_step "创建环境配置..."
$SSH_CMD "cat > $DEPLOY_DIR/.env" << ENVCONFIG
# 应用配置
BASE_DIR=$DEPLOY_DIR
UPLOAD_DIR=$DEPLOY_DIR/temp_uploads
LOG_DIR=$DEPLOY_DIR/logs

# Redis配置
REDIS_BROKER_URL=redis://redis:6379/0
REDIS_BACKEND_URL=redis://redis:6379/1

# API配置
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Celery配置
CELERY_WORKERS=4
CELERY_CONCURRENCY=2

# 日志配置
LOG_LEVEL=INFO
ENVCONFIG

print_success "环境配置完成"

# 8. 停止旧容器
print_step "停止旧容器（如果存在）..."
$SSH_CMD "cd $DEPLOY_DIR && docker-compose down 2>/dev/null || true"

# 9. 构建并启动
print_step "构建Docker镜像（可能需要几分钟）..."
$SSH_CMD "cd $DEPLOY_DIR && docker-compose build --no-cache"
print_success "镜像构建完成"

print_step "启动服务..."
$SSH_CMD "cd $DEPLOY_DIR && docker-compose up -d"
print_success "服务已启动"

# 10. 等待服务就绪
print_step "等待服务启动..."
sleep 15

# 11. 健康检查
print_step "执行健康检查..."
MAX_RETRIES=15
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if $SSH_CMD "curl -s -f http://localhost:8000/strategies > /dev/null 2>&1"; then
        print_success "API服务运行正常"
        break
    fi
    
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
        print_warning "健康检查超时，请手动检查服务状态"
        break
    fi
    
    print_info "等待服务就绪... ($RETRY_COUNT/$MAX_RETRIES)"
    sleep 3
done

# 12. 显示服务状态
print_step "服务状态"
$SSH_CMD "cd $DEPLOY_DIR && docker-compose ps"

# 清理临时文件
rm -rf "$TEMP_DIR"

# 部署完成摘要
echo ""
echo "================================================================================"
print_success "部署完成！"
echo "================================================================================"
echo ""
print_info "访问地址:"
echo "  API服务: http://$SERVER_HOST:8000"
echo "  API文档: http://$SERVER_HOST:8000/docs"
echo "  监控面板: http://$SERVER_HOST:5555"
echo ""
print_info "常用管理命令:"
echo "  查看日志:"
echo "    $SSH_CMD 'cd $DEPLOY_DIR && docker-compose logs -f'"
echo ""
echo "  查看指定服务日志:"
echo "    $SSH_CMD 'cd $DEPLOY_DIR && docker-compose logs -f api'"
echo "    $SSH_CMD 'cd $DEPLOY_DIR && docker-compose logs -f celery-worker'"
echo ""
echo "  重启服务:"
echo "    $SSH_CMD 'cd $DEPLOY_DIR && docker-compose restart'"
echo ""
echo "  停止服务:"
echo "    $SSH_CMD 'cd $DEPLOY_DIR && docker-compose down'"
echo ""
echo "  查看服务状态:"
echo "    $SSH_CMD 'cd $DEPLOY_DIR && docker-compose ps'"
echo ""
echo "  更新代码并重启:"
echo "    ./deploy_remote.sh -h $SERVER_HOST"
echo ""
echo "================================================================================"
