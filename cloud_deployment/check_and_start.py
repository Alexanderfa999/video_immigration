#!/usr/bin/env python3
"""检查服务器状态并启动服务"""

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
        output = stdout.read().decode('utf-8')
        if output:
            print(output)

    return stdout.channel.recv_exit_status()

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print("连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    # 检查当前状态
    print("=" * 60)
    print("检查服务状态...")
    print("=" * 60)
    execute_command(ssh, "ps aux | grep -E 'uvicorn|python.*api' | grep -v grep || echo '无运行中的服务'")

    print("\n" + "=" * 60)
    print("检查部署文件...")
    print("=" * 60)
    execute_command(ssh, f"ls -la {REMOTE_DIR}")

    print("\n" + "=" * 60)
    print("启动服务...")
    print("=" * 60)

    # 停止现有服务
    execute_command(ssh, "sudo pkill -f 'uvicorn.*api_sync' || true")
    time.sleep(2)

    # 启动服务
    execute_command(ssh, f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &")

    print("\n等待服务启动...")
    time.sleep(8)

    # 验证
    print("\n" + "=" * 60)
    print("验证服务...")
    print("=" * 60)
    execute_command(ssh, "ps aux | grep uvicorn | grep -v grep")

    print("\nAPI 健康检查:")
    execute_command(ssh, "curl -s http://localhost/health || echo '⚠️  服务尚未响应'")

    print("\n查看最近日志:")
    execute_command(ssh, f"tail -20 {REMOTE_DIR}/logs/api.log 2>/dev/null || echo '日志文件不存在'")

    print("\n" + "=" * 60)
    print("✅ 操作完成!")
    print("=" * 60)
    print(f"\n访问地址: http://{SERVER}")
    print(f"健康检查: http://{SERVER}/health")
    print(f"API 文档: http://{SERVER}/docs")
    print("=" * 60)

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
