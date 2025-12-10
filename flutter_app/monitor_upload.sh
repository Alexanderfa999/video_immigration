#!/bin/bash

# Flutter App 上传监控脚本
# 用于实时监控应用上传和后端处理情况

APP_PACKAGE="com.example.flutter_app"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Flutter App 上传实时监控${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查应用是否运行
if ! adb shell ps | grep -q "$APP_PACKAGE"; then
    echo -e "${RED}❌ 应用未运行${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 应用正在运行${NC}"
echo -e "${BLUE}📱 Package: $APP_PACKAGE${NC}"
echo ""

# 清除旧日志
adb logcat -c

echo -e "${CYAN}🔍 开始监控...${NC}"
echo -e "${YELLOW}提示: 现在可以在模拟器中选择视频并上传${NC}"
echo ""
echo -e "${GREEN}--- 应用日志 (前端) ---${NC}"
echo ""

# 监控应用日志
adb logcat | grep --line-buffered -E "\[VideoProvider\]|\[UploadService\]|flutter: |DioError|Exception" | while read -r line; do
    # 根据日志内容着色
    if echo "$line" | grep -q "Error\|Exception\|failed\|Failed"; then
        echo -e "${RED}$line${NC}"
    elif echo "$line" | grep -q "Success\|successful\|completed"; then
        echo -e "${GREEN}$line${NC}"
    elif echo "$line" | grep -q "Progress\|uploading\|Uploading"; then
        echo -e "${YELLOW}$line${NC}"
    elif echo "$line" | grep -q "\[VideoProvider\]\|\[UploadService\]"; then
        echo -e "${CYAN}$line${NC}"
    else
        echo "$line"
    fi
done
