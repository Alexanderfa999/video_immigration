#!/bin/bash

# 综合监控脚本
# 同时监控前端应用和后端服务

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

clear

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   完整系统监控${NC}"
echo -e "${GREEN}   前端 + 后端 实时监控${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

APP_PACKAGE="com.example.flutter_app"

# 1. 检查前端应用
echo -e "${CYAN}[1/3] 检查前端应用...${NC}"
if adb shell ps | grep -q "$APP_PACKAGE"; then
    echo -e "${GREEN}✅ Flutter App 运行中${NC}"
else
    echo -e "${RED}❌ Flutter App 未运行${NC}"
    echo -e "${YELLOW}请先在模拟器中打开应用${NC}"
fi

# 2. 检查后端服务
echo -e "\n${CYAN}[2/3] 检查后端服务...${NC}"
if lsof -i :8000 >/dev/null 2>&1; then
    echo -e "${GREEN}✅ 后端服务运行中 (端口 8000)${NC}"
    SERVER_PID=$(lsof -t -i:8000 | head -1)
    echo -e "${BLUE}   PID: $SERVER_PID${NC}"
else
    echo -e "${RED}❌ 后端服务未运行${NC}"
    echo -e "${YELLOW}需要启动后端服务！${NC}"
fi

# 3. 网络连接测试
echo -e "\n${CYAN}[3/3] 测试网络连接...${NC}"
PING_RESULT=$(adb shell ping -c 2 10.0.2.2 2>&1)
if echo "$PING_RESULT" | grep -q "2 received"; then
    echo -e "${GREEN}✅ 模拟器到主机网络连接正常${NC}"
    echo -e "${BLUE}   IP: 10.0.2.2 (主机)${NC}"
else
    echo -e "${RED}❌ 网络连接失败${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   开始实时监控${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}提示: 按 Ctrl+C 停止监控${NC}"
echo ""

# 清除旧日志
adb logcat -c

# 创建临时文件用于日志分流
FRONTEND_LOG="/tmp/flutter_monitor_$$"
BACKEND_LOG="/tmp/backend_monitor_$$"

# 清理函数
cleanup() {
    echo -e "\n${YELLOW}正在停止监控...${NC}"
    rm -f "$FRONTEND_LOG" "$BACKEND_LOG"
    exit 0
}

trap cleanup INT TERM

# 开始监控
{
    echo -e "${CYAN}╔════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║         实时监控已启动                 ║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════╝${NC}"
    echo ""

    # 同时监控前端和后端
    adb logcat | grep --line-buffered -E "\[VideoProvider\]|\[UploadService\]|flutter: |DioError|Exception|FilePickerUtils" &
    LOGCAT_PID=$!

    # 等待日志输出
    wait $LOGCAT_PID
}
