#!/usr/bin/env python3
"""继续完成部署"""

import paramiko
import time

SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22
REMOTE_DIR = "/home/ubuntu/video-app"

def execute_command(ssh, command, print_output=True):
    """执行命令并显示输出"""
    stdin, stdout, stderr = ssh.exec_command(command, get_pty=True)

    if print_output:
        while True:
            line = stdout.readline()
            if not line:
                break
            print(line.rstrip())

    return stdout.channel.recv_exit_status()

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print("连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    # 安装 docker-compose (使用国内镜像)
    print("=" * 60)
    print("安装 Docker Compose...")
    print("=" * 60)
    execute_command(ssh, f"sudo curl -SL https://github.com/docker/compose/releases/download/v2.24.0/docker-compose-linux-x86_64 -o /usr/local/bin/docker-compose && sudo chmod +x /usr/local/bin/docker-compose")

    # 验证安装
    print("\n验证 Docker Compose...")
    execute_command(ssh, "docker-compose --version")

    # 修改部署脚本
    print("\n" + "=" * 60)
    print("准备部署脚本...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && sed -i 's|APP_DIR=\"/root/video-app\"|APP_DIR=\"{REMOTE_DIR}\"|g' cloud_deployment/deploy.sh")
    execute_command(ssh, f"cd {REMOTE_DIR} && sed -i 's|apt-get|sudo apt-get|g' cloud_deployment/deploy.sh")
    execute_command(ssh, f"cd {REMOTE_DIR} && sed -i 's|systemctl|sudo systemctl|g' cloud_deployment/deploy.sh")
    execute_command(ssh, f"cd {REMOTE_DIR} && chmod +x cloud_deployment/deploy.sh cloud_deployment/server-setup.sh")

    # 执行server-setup脚本
    print("\n" + "=" * 60)
    print("开始部署服务...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && sudo bash cloud_deployment/server-setup.sh")

    print("\n" + "=" * 60)
    print("✅ 部署完成!")
    print("=" * 60)

    # 验证
    print("\n检查服务状态...")
    execute_command(ssh, f"cd {REMOTE_DIR} && docker-compose -f cloud_deployment/docker-compose.yml ps")

    print("\nAPI 健康检查...")
    execute_command(ssh, "curl -s http://localhost/health || echo '服务尚未完全启动'")

    print("\n" + "=" * 60)
    print("访问信息:")
    print(f"  - API 地址: http://{SERVER}")
    print(f"  - 健康检查: http://{SERVER}/health")
    print(f"  - API 文档: http://{SERVER}/docs")
    print("=" * 60)

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
