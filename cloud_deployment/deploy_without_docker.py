#!/usr/bin/env python3
"""不使用 Docker 直接部署"""

import paramiko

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

    print("=" * 60)
    print("方案 B: 不使用 Docker，直接运行 Python 服务")
    print("=" * 60)

    # 安装系统依赖
    print("\n安装系统依赖...")
    execute_command(ssh, "sudo apt-get update -qq && sudo apt-get install -y python3 python3-pip python3-venv ffmpeg")

    # 创建虚拟环境
    print("\n创建 Python 虚拟环境...")
    execute_command(ssh, f"cd {REMOTE_DIR} && python3 -m venv venv")

    # 安装 Python 依赖
    print("\n安装 Python 依赖...")
    execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple")

    # 创建必要目录
    print("\n创建工作目录...")
    execute_command(ssh, f"cd {REMOTE_DIR} && mkdir -p temp_uploads processed_videos logs")

    # 停止现有服务
    print("\n停止现有服务...")
    execute_command(ssh, "sudo pkill -f 'uvicorn.*api_sync' || true")

    # 启动服务
    print("\n启动 API 服务...")
    execute_command(ssh, f"""cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &""")

    print("\n等待服务启动...")
    import time
    time.sleep(5)

    # 验证
    print("\n检查服务状态...")
    execute_command(ssh, "ps aux | grep uvicorn | grep -v grep")

    print("\nAPI 健康检查...")
    execute_command(ssh, "curl -s http://localhost/health || echo '服务尚未响应'")

    print("\n" + "=" * 60)
    print("✅ 部署完成!")
    print("=" * 60)
    print(f"\n访问地址: http://{SERVER}")
    print(f"健康检查: http://{SERVER}/health")
    print(f"API 文档: http://{SERVER}/docs")
    print("\n管理命令:")
    print(f"  - 查看日志: ssh {USERNAME}@{SERVER} 'tail -f {REMOTE_DIR}/logs/api.log'")
    print(f"  - 重启服务: ssh {USERNAME}@{SERVER} 'sudo pkill -f uvicorn && cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &'")
    print(f"  - 停止服务: ssh {USERNAME}@{SERVER} 'sudo pkill -f uvicorn'")
    print("=" * 60)

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
