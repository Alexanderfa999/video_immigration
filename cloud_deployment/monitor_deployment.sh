#!/bin/bash
# 监控部署进度

echo "开始监控云服务器部署状态..."
echo "服务器: 175.178.203.220"
echo ""

for i in {1..20}; do
    echo "=== 第 $i 次检查 ($(date '+%H:%M:%S')) ==="

    # 检查 API 健康状态
    if curl -m 2 -s http://175.178.203.220/health > /dev/null 2>&1; then
        echo "✅ API 已启动并响应!"
        echo ""
        echo "健康检查:"
        curl -s http://175.178.203.220/health
        echo ""
        echo ""
        echo "完整响应测试:"
        curl -I http://175.178.203.220/docs 2>&1 | head -10
        echo ""
        exit 0
    else
        echo "⏳ API 尚未响应，继续等待..."
    fi

    echo ""

    # 等待15秒后再次检查
    if [ $i -lt 20 ]; then
        sleep 15
    fi
done

echo ""
echo "⚠️  等待超时，API 仍未响应"
echo "建议手动检查服务器状态"
