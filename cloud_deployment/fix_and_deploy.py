#!/usr/bin/env python3
"""修复依赖问题并部署"""

import paramiko
import time

SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22
REMOTE_DIR = "/home/ubuntu/video-app"

def execute_command(ssh, command, print_output=True):
    """执行命令并显示输出"""
    print(f"$ {command}")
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
    print("安装基础构建工具...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/pip install setuptools wheel -i https://pypi.tuna.tsinghua.edu.cn/simple")

    print("\n" + "=" * 60)
    print("逐个安装依赖（避免兼容性问题）...")
    print("=" * 60)

    # 核心依赖
    core_deps = [
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "python-multipart==0.0.6",
        "requests==2.31.0",
    ]

    for dep in core_deps:
        print(f"\n安装 {dep}...")
        execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/pip install {dep} -i https://pypi.tuna.tsinghua.edu.cn/simple")

    print("\n" + "=" * 60)
    print("停止现有服务...")
    print("=" * 60)
    execute_command(ssh, "sudo pkill -f 'uvicorn.*api_sync' || true")
    time.sleep(2)

    print("\n" + "=" * 60)
    print("测试启动服务...")
    print("=" * 60)
    # 先测试能否正常导入
    execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/python -c 'import app.api_sync; print(\"✅ 模块导入成功\")'")

    print("\n启动服务...")
    execute_command(ssh, f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &")

    print("\n等待服务启动...")
    time.sleep(10)

    print("\n" + "=" * 60)
    print("验证服务...")
    print("=" * 60)
    execute_command(ssh, "ps aux | grep uvicorn | grep -v grep || echo '⚠️  uvicorn 进程未找到'")

    print("\nAPI 健康检查:")
    for i in range(5):
        time.sleep(2)
        result = execute_command(ssh, "curl -s http://localhost/health 2>&1")
        if result == 0:
            break
        print(f"  尝试 {i+1}/5...")

    print("\n查看日志:")
    execute_command(ssh, f"tail -50 {REMOTE_DIR}/logs/api.log 2>/dev/null || echo '日志文件不存在'")

    print("\n" + "=" * 60)
    print("✅ 部署完成!")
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
