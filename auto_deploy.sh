#!/bin/bash
# 自动部署脚本（使用密码登录）

set -e

CLOUD_IP="175.178.203.220"
CLOUD_USER="ubuntu"
CLOUD_PASS="Fdxlaq999"
DEPLOY_DIR="~/video-dedup-app"

echo "========================================="
echo "   自动部署到云服务器"
echo "   服务器: $CLOUD_IP"
echo "========================================="
echo ""

# 检查 expect 是否安装
if ! command -v expect &> /dev/null; then
    echo "❌ expect 未安装"
    echo "请安装: brew install expect"
    exit 1
fi

echo "步骤1: 创建服务器目录..."

# 使用 expect 创建目录
expect << EOF
set timeout 30
spawn ssh ${CLOUD_USER}@${CLOUD_IP} "mkdir -p ${DEPLOY_DIR}/temp_uploads ${DEPLOY_DIR}/logs"
expect {
    "password:" {
        send "${CLOUD_PASS}\r"
        exp_continue
    }
    "yes/no" {
        send "yes\r"
        exp_continue
    }
    eof
}
EOF

echo "✅ 目录创建完成"
echo ""
echo "步骤2: 上传部署文件..."

# 上传 app 目录
expect << EOF
set timeout 300
spawn scp -r deploy_package/app ${CLOUD_USER}@${CLOUD_IP}:${DEPLOY_DIR}/
expect {
    "password:" {
        send "${CLOUD_PASS}\r"
        exp_continue
    }
    "yes/no" {
        send "yes\r"
        exp_continue
    }
    eof
}
EOF

echo "  ✅ app/ 已上传"

# 上传其他文件
for file in Dockerfile docker-compose.yml requirements.txt setup_server.sh; do
    expect << EOF
set timeout 60
spawn scp deploy_package/$file ${CLOUD_USER}@${CLOUD_IP}:${DEPLOY_DIR}/
expect {
    "password:" {
        send "${CLOUD_PASS}\r"
        exp_continue
    }
    eof
}
EOF
    echo "  ✅ $file 已上传"
done

echo "✅ 所有文件上传完成"
echo ""
echo "步骤3: 在服务器上执行部署..."

# 执行部署脚本
expect << EOF
set timeout 600
spawn ssh ${CLOUD_USER}@${CLOUD_IP} "cd ${DEPLOY_DIR} && chmod +x setup_server.sh && bash setup_server.sh"
expect {
    "password:" {
        send "${CLOUD_PASS}\r"
        exp_continue
    }
    eof
}
EOF

echo ""
echo "步骤4: 配置防火墙..."

expect << EOF
set timeout 60
spawn ssh ${CLOUD_USER}@${CLOUD_IP} "sudo ufw allow 22/tcp && sudo ufw allow 8000/tcp && sudo ufw --force enable"
expect {
    "password:" {
        send "${CLOUD_PASS}\r"
        exp_continue
    }
    "*password*" {
        send "${CLOUD_PASS}\r"
        exp_continue
    }
    eof
}
EOF

echo "✅ 防火墙配置完成"
echo ""
echo "步骤5: 验证部署..."

sleep 5

if curl -f http://${CLOUD_IP}:8000/health > /dev/null 2>&1; then
    echo ""
    echo "========================================="
    echo "✅ 部署成功！"
    echo "========================================="
    echo ""
    echo "🌐 服务地址:"
    echo "  http://${CLOUD_IP}:8000"
    echo ""
    echo "🧪 测试命令:"
    echo "  curl http://${CLOUD_IP}:8000/health"
    echo ""
    echo "📱 下一步:"
    echo "  1. 修改 Flutter 应用服务器地址为: http://${CLOUD_IP}:8000"
    echo "  2. 重新编译 APK"
    echo "  3. 在手机上测试"
    echo ""
else
    echo ""
    echo "⚠️  无法从外网访问服务"
    echo ""
    echo "可能原因:"
    echo "  1. 服务正在启动（稍等1-2分钟再试）"
    echo "  2. 腾讯云防火墙未开放端口8000"
    echo ""
    echo "手动检查:"
    echo "  ssh ${CLOUD_USER}@${CLOUD_IP}"
    echo "  curl http://localhost:8000/health"
    echo ""
    echo "腾讯云防火墙配置:"
    echo "  https://console.cloud.tencent.com/lighthouse/instance/detail"
    echo "  添加规则: TCP 端口 8000, 允许"
    echo ""
fi
