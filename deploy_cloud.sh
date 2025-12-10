#!/bin/bash
################################################################################
# 视频反查重系统 - 云服务器部署脚本
# 服务器: 175.178.203.220 (Ubuntu 24.04 LTS)
################################################################################

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 服务器配置
CLOUD_IP="175.178.203.220"
CLOUD_USER="ubuntu"
DEPLOY_DIR="~/video-dedup-app"

# 打印函数
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 显示横幅
show_banner() {
    echo "================================================================================"
    echo "                   视频反查重系统 - 云服务器部署"
    echo "            服务器: ${CLOUD_IP}"
    echo "================================================================================"
    echo ""
}

# 检查本地依赖
check_local_deps() {
    print_info "检查本地依赖..."

    if ! command -v rsync &> /dev/null; then
        print_error "rsync 未安装，请先安装 rsync"
        exit 1
    fi

    if ! command -v ssh &> /dev/null; then
        print_error "ssh 未安装"
        exit 1
    fi

    print_success "本地依赖检查通过"
}

# 创建部署包
create_deployment_package() {
    print_info "创建部署包..."

    # 创建临时部署目录
    rm -rf deploy_package
    mkdir -p deploy_package

    # 复制必要文件
    print_info "复制应用文件..."
    cp -r app deploy_package/
    cp requirements.txt deploy_package/
    cp Dockerfile.cloud deploy_package/Dockerfile
    cp docker-compose.cloud.yml deploy_package/docker-compose.yml

    # 创建 .dockerignore
    cat > deploy_package/.dockerignore << 'EOF'
__pycache__
*.pyc
*.pyo
*.pyd
.Python
*.so
*.egg
*.egg-info
venv/
.env
.git/
.gitignore
temp_uploads/*
logs/*
.DS_Store
EOF

    # 创建远程部署脚本
    cat > deploy_package/setup_server.sh << 'SETUPEOF'
#!/bin/bash
# 服务器端设置脚本

set -e

echo "开始服务器端部署..."

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "Docker 未安装，请先安装 Docker"
    exit 1
fi

# 检查 docker-compose
if ! command -v docker-compose &> /dev/null; then
    echo "安装 docker-compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# 创建必要目录
mkdir -p temp_uploads logs

# 停止旧容器
echo "停止旧容器..."
sudo docker-compose down 2>/dev/null || true

# 清理旧镜像（可选）
# sudo docker system prune -f

# 构建新镜像
echo "构建 Docker 镜像..."
sudo docker-compose build --no-cache

# 启动服务
echo "启动服务..."
sudo docker-compose up -d

# 等待服务启动
echo "等待服务启动..."
sleep 15

# 健康检查
echo "执行健康检查..."
max_retries=10
retry_count=0

while [ $retry_count -lt $max_retries ]; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ 服务启动成功！"
        echo ""
        echo "服务地址: http://$(hostname -I | awk '{print $1}'):8000"
        echo "健康检查: http://$(hostname -I | awk '{print $1}'):8000/health"
        echo ""
        echo "查看日志: sudo docker-compose logs -f"
        echo "停止服务: sudo docker-compose down"
        echo "重启服务: sudo docker-compose restart"
        exit 0
    fi

    retry_count=$((retry_count + 1))
    echo "等待服务启动... ($retry_count/$max_retries)"
    sleep 3
done

echo "❌ 服务启动失败，请检查日志: sudo docker-compose logs"
exit 1
SETUPEOF

    chmod +x deploy_package/setup_server.sh

    print_success "部署包创建完成: deploy_package/"
}

# 上传到服务器
upload_to_server() {
    print_info "上传部署包到云服务器..."

    # 测试SSH连接
    print_info "测试SSH连接..."
    if ! ssh -o ConnectTimeout=10 ${CLOUD_USER}@${CLOUD_IP} "echo '连接成功'" 2>/dev/null; then
        print_error "无法连接到服务器 ${CLOUD_USER}@${CLOUD_IP}"
        print_info "请确保:"
        print_info "  1. 已在腾讯云控制台设置SSH密钥"
        print_info "  2. 防火墙已开放SSH端口(22)"
        print_info "  3. 本地SSH密钥已配置"
        exit 1
    fi

    # 在服务器上创建部署目录
    print_info "创建部署目录..."
    ssh ${CLOUD_USER}@${CLOUD_IP} "mkdir -p ${DEPLOY_DIR}"

    # 使用 rsync 上传（更高效）
    print_info "上传文件（使用 rsync）..."
    rsync -avz --delete --progress deploy_package/ ${CLOUD_USER}@${CLOUD_IP}:${DEPLOY_DIR}/

    print_success "文件上传完成"
}

# 在服务器上执行部署
deploy_on_server() {
    print_info "在服务器上执行部署..."

    ssh ${CLOUD_USER}@${CLOUD_IP} "cd ${DEPLOY_DIR} && bash setup_server.sh"

    print_success "部署完成！"
}

# 配置防火墙
configure_firewall() {
    print_info "配置服务器防火墙..."

    ssh ${CLOUD_USER}@${CLOUD_IP} << 'FIREWALLEOF'
# 检查 ufw 状态
if command -v ufw &> /dev/null; then
    sudo ufw allow 8000/tcp
    sudo ufw status
    echo "✅ UFW 防火墙已配置"
else
    echo "⚠️  UFW 未安装，跳过防火墙配置"
fi
FIREWALLEOF

    print_warning "请确保在腾讯云控制台也开放了端口 8000"
    print_info "路径: 轻量应用服务器 → 实例 → 防火墙 → 添加规则"
    print_info "规则: 允许 TCP:8000"
}

# 验证部署
verify_deployment() {
    print_info "验证部署..."

    print_info "从本地测试服务..."
    if curl -f http://${CLOUD_IP}:8000/health > /dev/null 2>&1; then
        print_success "✅ 服务可从公网访问！"
        echo ""
        echo "服务地址: http://${CLOUD_IP}:8000"
        echo "健康检查: http://${CLOUD_IP}:8000/health"
        echo ""
    else
        print_warning "⚠️  无法从本地访问服务"
        print_info "可能的原因:"
        print_info "  1. 服务尚未完全启动（稍等片刻再试）"
        print_info "  2. 腾讯云防火墙未开放端口 8000"
        print_info "  3. 服务器防火墙配置有问题"
        echo ""
        print_info "请在服务器上手动检查:"
        print_info "  ssh ${CLOUD_USER}@${CLOUD_IP}"
        print_info "  curl http://localhost:8000/health"
    fi
}

# 显示部署后信息
show_post_deployment_info() {
    echo ""
    echo "================================================================================"
    print_success "云服务器部署完成！"
    echo "================================================================================"
    echo ""
    echo "📍 服务器信息:"
    echo "  - 公网IP: ${CLOUD_IP}"
    echo "  - 服务端口: 8000"
    echo "  - 部署目录: ${DEPLOY_DIR}"
    echo ""
    echo "🌐 服务地址:"
    echo "  - API: http://${CLOUD_IP}:8000"
    echo "  - 健康检查: http://${CLOUD_IP}:8000/health"
    echo ""
    echo "🔧 管理命令 (在服务器上执行):"
    echo "  ssh ${CLOUD_USER}@${CLOUD_IP}"
    echo "  cd ${DEPLOY_DIR}"
    echo "  sudo docker-compose logs -f       # 查看日志"
    echo "  sudo docker-compose ps            # 查看容器状态"
    echo "  sudo docker-compose restart       # 重启服务"
    echo "  sudo docker-compose down          # 停止服务"
    echo ""
    echo "📱 下一步:"
    echo "  1. 修改 Flutter 应用的服务器地址为: http://${CLOUD_IP}:8000"
    echo "  2. 重新编译 APK"
    echo "  3. 在手机上测试"
    echo ""
}

# 显示帮助
show_help() {
    echo "用法: ./deploy_cloud.sh [选项]"
    echo ""
    echo "选项:"
    echo "  -p, --package-only     仅创建部署包，不上传"
    echo "  -u, --upload-only      仅上传文件，不执行部署"
    echo "  -d, --deploy-only      仅执行部署（假设文件已上传）"
    echo "  -h, --help             显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  ./deploy_cloud.sh                  # 完整部署流程"
    echo "  ./deploy_cloud.sh -p               # 仅创建部署包"
    echo "  ./deploy_cloud.sh -u               # 仅上传文件"
    echo ""
}

# 主函数
main() {
    show_banner

    # 默认执行完整流程
    PACKAGE_ONLY=0
    UPLOAD_ONLY=0
    DEPLOY_ONLY=0

    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            -p|--package-only)
                PACKAGE_ONLY=1
                shift
                ;;
            -u|--upload-only)
                UPLOAD_ONLY=1
                shift
                ;;
            -d|--deploy-only)
                DEPLOY_ONLY=1
                shift
                ;;
            -h|--help)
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

    # 检查本地依赖
    check_local_deps

    # 执行流程
    if [ $PACKAGE_ONLY -eq 1 ]; then
        create_deployment_package
        print_success "部署包已创建: deploy_package/"
        exit 0
    fi

    if [ $UPLOAD_ONLY -eq 1 ]; then
        if [ ! -d deploy_package ]; then
            create_deployment_package
        fi
        upload_to_server
        exit 0
    fi

    if [ $DEPLOY_ONLY -eq 1 ]; then
        deploy_on_server
        configure_firewall
        verify_deployment
        show_post_deployment_info
        exit 0
    fi

    # 完整流程
    create_deployment_package
    upload_to_server
    deploy_on_server
    configure_firewall
    verify_deployment
    show_post_deployment_info
}

# 运行主函数
main "$@"
