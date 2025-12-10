#!/usr/bin/expect -f
# 使用 expect 自动化 SSH 部署

set timeout 300
set password "Fdxlaq999"
set server "ubuntu@175.178.203.220"

# 检查服务器环境
spawn ssh -o StrictHostKeyChecking=no $server "uname -a && df -h && docker --version 2>&1 || echo 'Docker未安装'"
expect {
    "password:" { send "$password\r" }
}
expect eof

# 上传部署包
spawn scp -o StrictHostKeyChecking=no deploy-package.tar.gz $server:/tmp/
expect {
    "password:" { send "$password\r" }
}
expect eof

# 执行部署
spawn ssh -o StrictHostKeyChecking=no $server
expect {
    "password:" { send "$password\r" }
}

expect "$ "
send "cd /tmp && tar -xzf deploy-package.tar.gz\r"
expect "$ "
send "bash cloud_deployment/deploy.sh\r"
expect "$ "
send "exit\r"
expect eof
