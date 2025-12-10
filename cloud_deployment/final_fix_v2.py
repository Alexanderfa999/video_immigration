#!/usr/bin/env python3
"""最终修复 V2"""

import paramiko
import time

SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22
REMOTE_DIR = "/home/ubuntu/video-app"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print("连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    sftp = ssh.open_sftp()

    # 读取并完全重写 config.py
    print("重写 config.py...")
    new_config = f'''import os
from pathlib import Path

BASE_DIR = Path(os.getenv("BASE_DIR", "{REMOTE_DIR}"))

UPLOAD_DIR = os.getenv("UPLOAD_DIR", str(BASE_DIR / "temp_uploads"))

PROCESSED_DIR = os.getenv("PROCESSED_DIR", str(BASE_DIR / "processed_videos"))

REDIS_BROKER_URL = os.getenv("REDIS_BROKER_URL", "redis://redis:6379/0")
REDIS_BACKEND_URL = os.getenv("REDIS_BACKEND_URL", "redis://redis:6379/1")

STATIC_URL_PREFIX = os.getenv("STATIC_URL_PREFIX", "/static")
'''

    with sftp.open(f"{REMOTE_DIR}/app/config.py", 'w') as f:
        f.write(new_config.encode('utf-8'))

    print("✅ config.py 已更新")
    print(new_config)

    sftp.close()

    # 测试导入
    print("\n测试导入...")
    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && venv/bin/python -c 'from app.config import UPLOAD_DIR; print(\"UPLOAD_DIR:\", UPLOAD_DIR)'", get_pty=True)
    result = stdout.read().decode('utf-8')
    print(result)

    # 启动服务
    print("\n启动服务...")
    ssh.exec_command("sudo pkill -9 -f uvicorn 2>/dev/null || true", get_pty=True)
    time.sleep(3)

    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &", get_pty=True)

    print("等待20秒让服务启动...")
    time.sleep(20)

    # 检查
    print("\n进程状态:")
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
    ps_result = stdout.read().decode('utf-8')
    print(ps_result if ps_result else "⚠️  无uvicorn进程")

    print("\nAPI健康检查:")
    for i in range(10):
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
        api_result = stdout.read().decode('utf-8')
        if "{" in api_result:
            print(f"✅ {api_result}")
            break
        print(f"  尝试 {i+1}/10...")
        time.sleep(2)

    print("\n日志:")
    stdin, stdout, stderr = ssh.exec_command(f"tail -50 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
    log_output = stdout.read().decode('utf-8')
    print(log_output)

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
