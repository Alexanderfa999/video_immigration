#!/bin/bash
################################################################################
# 快速部署脚本 - 从配置文件读取服务器信息
################################################################################

set -e

# 检查配置文件
if [ ! -f "server_config" ]; then
    echo "错误: 未找到 server_config 文件"
    echo "请先复制 server_config.example 为 server_config 并配置服务器信息"
    exit 1
fi

# 加载配置
source server_config

# 构建部署命令
DEPLOY_CMD="./deploy_remote.sh -h $SERVER_HOST"

[ -n "$SERVER_USER" ] && DEPLOY_CMD="$DEPLOY_CMD -u $SERVER_USER"
[ -n "$SERVER_PORT" ] && DEPLOY_CMD="$DEPLOY_CMD -p $SERVER_PORT"
[ -n "$SERVER_KEY" ] && DEPLOY_CMD="$DEPLOY_CMD -k $SERVER_KEY"
[ -n "$DEPLOY_DIR" ] && DEPLOY_CMD="$DEPLOY_CMD -d $DEPLOY_DIR"

# 执行部署
echo "执行部署命令: $DEPLOY_CMD"
echo ""
eval $DEPLOY_CMD
