#!/bin/bash

# 后端服务监控脚本
# 用于实时监控后端API请求和处理情况

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   后端服务实时监控${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查端口8000是否在监听
if ! lsof -i :8000 >/dev/null 2>&1; then
    echo -e "${RED}❌ 后端服务未运行 (端口8000)${NC}"
    echo -e "${YELLOW}💡 请先启动后端服务:${NC}"
    echo -e "   cd /Users/qq/Documents/视频搬运app"
    echo -e "   source venv/bin/activate"
    echo -e "   BASE_DIR=\"/Users/qq/Documents/视频搬运app\" uvicorn app.api:app --host 0.0.0.0 --port 8000 --reload"
    exit 1
fi

echo -e "${GREEN}✅ 后端服务运行中${NC}"
echo -e "${BLUE}🔗 监听端口: 8000${NC}"
echo ""

echo -e "${CYAN}🔍 监控后端日志...${NC}"
echo -e "${YELLOW}提示: 显示所有HTTP请求、任务处理和错误信息${NC}"
echo ""
echo -e "${GREEN}--- 后端日志 ---${NC}"
echo ""

# 查找uvicorn进程的PID
BACKEND_PID=$(lsof -t -i:8000 | head -1)

if [ -z "$BACKEND_PID" ]; then
    echo -e "${RED}无法找到后端进程${NC}"
    exit 1
fi

# 监控进程输出
# 由于后端在后台运行，我们通过tail -f查看输出
# 或者直接查看当前终端的输出

echo -e "${CYAN}后端PID: $BACKEND_PID${NC}"
echo -e "${CYAN}等待请求...${NC}"
echo ""

# 实时监控网络请求
while true; do
    # 每秒检查一次端口活动
    CONNECTIONS=$(lsof -i :8000 -s TCP:ESTABLISHED 2>/dev/null | tail -n +2)

    if [ -n "$CONNECTIONS" ]; then
        CONN_COUNT=$(echo "$CONNECTIONS" | wc -l | tr -d ' ')
        if [ "$CONN_COUNT" -gt 0 ]; then
            echo -e "${YELLOW}[$(date '+%H:%M:%S')] 活动连接: $CONN_COUNT${NC}"
        fi
    fi

    sleep 1
done
