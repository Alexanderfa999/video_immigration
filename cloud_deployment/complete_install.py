#!/usr/bin/env python3
"""完整安装并启动"""

import paramiko
import time

SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22
REMOTE_DIR = "/home/ubuntu/video-app"

def execute_command(ssh, command, print_output=True, timeout=600):
    """执行命令并显示输出"""
    print(f"$ {command}")
    stdin, stdout, stderr = ssh.exec_command(command, get_pty=True)

    if print_output:
        # 实时显示输出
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

    print("=" * 60)
    print("检查并创建虚拟环境...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && ls -la venv/bin/python3 || python3 -m venv venv")

    print("\n" + "=" * 60)
    print("安装 Python 依赖 (使用清华镜像)...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/pip install --upgrade pip")
    execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100")

    print("\n" + "=" * 60)
    print("创建必要目录...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && mkdir -p temp_uploads processed_videos logs && chmod 777 temp_uploads processed_videos logs")

    print("\n" + "=" * 60)
    print("停止现有服务...")
    print("=" * 60)
    execute_command(ssh, "sudo pkill -f 'uvicorn.*api_sync' || true")
    time.sleep(2)

    print("\n" + "=" * 60)
    print("启动 API 服务...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &")

    print("\n等待服务启动...")
    time.sleep(10)

    print("\n" + "=" * 60)
    print("验证服务...")
    print("=" * 60)
    execute_command(ssh, "ps aux | grep uvicorn | grep -v grep || echo '⚠️  uvicorn 进程未找到'")

    print("\nAPI 健康检查:")
    execute_command(ssh, "sleep 3 && curl -s http://localhost/health || echo '⚠️  API 尚未响应'")

    print("\n查看日志 (最后30行):")
    execute_command(ssh, f"tail -30 {REMOTE_DIR}/logs/api.log 2>/dev/null || echo '日志文件尚未生成'")

    print("\n" + "=" * 60)
    print("✅ 部署完成!")
    print("=" * 60)
    print(f"\n访问地址: http://{SERVER}")
    print(f"健康检查: http://{SERVER}/health")
    print(f"API 文档: http://{SERVER}/docs")
    print("\n管理命令:")
    print(f"  - 查看日志: ssh {USERNAME}@{SERVER} 'tail -f {REMOTE_DIR}/logs/api.log'")
    print(f"  - 重启: ssh {USERNAME}@{SERVER} 'sudo pkill -f uvicorn && cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &'")
    print("=" * 60)

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
