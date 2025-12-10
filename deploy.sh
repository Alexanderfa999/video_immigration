#!/bin/bash
################################################################################
# 视频反查重系统 - 一键部署脚本
# 支持Docker和本地部署两种方式
################################################################################

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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
    echo "                    视频反查重系统 - 一键部署脚本"
    echo "================================================================================"
    echo ""
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        return 1
    fi
    return 0
}

# 检查系统依赖
check_dependencies() {
    print_info "检查系统依赖..."
    
    local missing_deps=()
    
    if [ "$DEPLOY_MODE" = "docker" ]; then
        if ! check_command docker; then
            missing_deps+=("docker")
        fi
        if ! check_command docker-compose; then
            missing_deps+=("docker-compose")
        fi
    else
        if ! check_command python3; then
            missing_deps+=("python3")
        fi
        if ! check_command ffmpeg; then
            missing_deps+=("ffmpeg")
        fi
        if ! check_command redis-server; then
            missing_deps+=("redis-server")
        fi
    fi
    
    if [ ${#missing_deps[@]} -ne 0 ]; then
        print_error "缺少以下依赖: ${missing_deps[*]}"
        print_info "请先安装缺少的依赖后再运行部署脚本"
        exit 1
    fi
    
    print_success "所有依赖检查通过"
}

# Docker部署
deploy_docker() {
    print_info "开始Docker部署..."
    
    # 检查.env文件
    if [ ! -f .env ]; then
        print_warning ".env 文件不存在，从模板创建..."
        cp .env.example .env
        print_info "请编辑 .env 文件配置您的环境变量"
    fi
    
    # 停止旧容器
    print_info "停止旧容器（如果存在）..."
    docker-compose down 2>/dev/null || true
    
    # 构建镜像
    print_info "构建Docker镜像..."
    docker-compose build
    
    # 启动服务
    print_info "启动服务..."
    docker-compose up -d
    
    # 等待服务启动
    print_info "等待服务启动..."
    sleep 10
    
    # 检查服务状态
    print_info "检查服务状态..."
    docker-compose ps
    
    print_success "Docker部署完成！"
    print_info ""
    print_info "服务访问地址:"
    print_info "  - API服务: http://localhost:8000"
    print_info "  - API文档: http://localhost:8000/docs"
    print_info "  - Flower监控: http://localhost:5555"
    print_info ""
    print_info "查看日志: docker-compose logs -f"
    print_info "停止服务: docker-compose down"
    print_info "重启服务: docker-compose restart"
}

# 本地部署
deploy_local() {
    print_info "开始本地部署..."
    
    # 创建虚拟环境
    if [ ! -d "venv" ]; then
        print_info "创建Python虚拟环境..."
        python3 -m venv venv
    fi
    
    # 激活虚拟环境
    print_info "激活虚拟环境..."
    source venv/bin/activate
    
    # 安装依赖
    print_info "安装Python依赖..."
    pip install -r requirements.txt
    
    # 创建必要的目录
    print_info "创建必要的目录..."
    mkdir -p temp_uploads logs
    
    # 检查Redis
    print_info "检查Redis服务..."
    if ! pgrep -x redis-server > /dev/null; then
        print_warning "Redis未运行，正在启动..."
        redis-server --daemonize yes
    fi
    
    # 创建systemd服务文件（可选）
    if [ -f /etc/systemd/system/ ]; then
        print_info "创建systemd服务文件..."
        create_systemd_service
    fi
    
    print_success "本地部署完成！"
    print_info ""
    print_info "启动服务:"
    print_info "  1. 启动API服务: uvicorn app.api:app --host 0.0.0.0 --port 8000 --workers 4"
    print_info "  2. 启动Worker: celery -A app.tasks worker --loglevel=info --concurrency=2"
    print_info "  3. 启动Flower: celery -A app.tasks flower --port=5555"
    print_info ""
    print_info "或使用supervisor/systemd管理服务"
}

# 创建systemd服务文件
create_systemd_service() {
    local CURRENT_DIR=$(pwd)
    local VENV_PATH="${CURRENT_DIR}/venv"
    
    # API服务
    cat > /tmp/video-dedup-api.service << APIEOF
[Unit]
Description=Video Dedup API Service
After=network.target redis.service

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=${CURRENT_DIR}
Environment="PATH=${VENV_PATH}/bin"
ExecStart=${VENV_PATH}/bin/uvicorn app.api:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
APIEOF
    
    # Celery Worker服务
    cat > /tmp/video-dedup-worker.service << WORKEREOF
[Unit]
Description=Video Dedup Celery Worker
After=network.target redis.service

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=${CURRENT_DIR}
Environment="PATH=${VENV_PATH}/bin"
ExecStart=${VENV_PATH}/bin/celery -A app.tasks worker --loglevel=info --concurrency=2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
WORKEREOF
    
    print_info "Systemd服务文件已创建在 /tmp 目录"
    print_info "请使用以下命令安装:"
    print_info "  sudo cp /tmp/video-dedup-*.service /etc/systemd/system/"
    print_info "  sudo systemctl daemon-reload"
    print_info "  sudo systemctl enable video-dedup-api video-dedup-worker"
    print_info "  sudo systemctl start video-dedup-api video-dedup-worker"
}

# 健康检查
health_check() {
    print_info "执行健康检查..."
    
    local api_url="http://localhost:8000/strategies"
    local max_retries=10
    local retry_count=0
    
    while [ $retry_count -lt $max_retries ]; do
        if curl -s -f "$api_url" > /dev/null 2>&1; then
            print_success "API服务健康检查通过"
            return 0
        fi
        
        retry_count=$((retry_count + 1))
        print_info "等待API服务启动... ($retry_count/$max_retries)"
        sleep 3
    done
    
    print_error "API服务健康检查失败"
    return 1
}

# 显示帮助
show_help() {
    echo "用法: ./deploy.sh [选项]"
    echo ""
    echo "选项:"
    echo "  -m, --mode MODE        部署模式 (docker|local) [默认: docker]"
    echo "  -c, --check            仅检查依赖，不执行部署"
    echo "  -h, --help             显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  ./deploy.sh                    # Docker部署"
    echo "  ./deploy.sh -m local           # 本地部署"
    echo "  ./deploy.sh -c                 # 仅检查依赖"
    echo ""
}

# 主函数
main() {
    show_banner
    
    # 默认值
    DEPLOY_MODE="docker"
    CHECK_ONLY=0
    
    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            -m|--mode)
                DEPLOY_MODE="$2"
                shift 2
                ;;
            -c|--check)
                CHECK_ONLY=1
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
    
    # 验证部署模式
    if [ "$DEPLOY_MODE" != "docker" ] && [ "$DEPLOY_MODE" != "local" ]; then
        print_error "无效的部署模式: $DEPLOY_MODE"
        print_info "支持的模式: docker, local"
        exit 1
    fi
    
    # 检查依赖
    check_dependencies
    
    if [ $CHECK_ONLY -eq 1 ]; then
        print_success "依赖检查完成，退出"
        exit 0
    fi
    
    # 执行部署
    print_info "部署模式: $DEPLOY_MODE"
    echo ""
    
    if [ "$DEPLOY_MODE" = "docker" ]; then
        deploy_docker
    else
        deploy_local
    fi
    
    # 健康检查
    if [ "$DEPLOY_MODE" = "docker" ]; then
        health_check
    fi
    
    echo ""
    echo "================================================================================"
    print_success "部署完成！"
    echo "================================================================================"
}

# 运行主函数
main "$@"
