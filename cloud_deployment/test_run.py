#!/usr/bin/env python3
"""测试运行"""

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

    print("=" * 60)
    print("前台测试运行 uvicorn (10秒后会timeout)...")
    print("=" * 60)

    # 前台运行看错误
    channel = ssh.get_transport().open_session()
    channel.exec_command(f"cd {REMOTE_DIR} && venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 8000")

    # 读取10秒的输出
    channel.settimeout(10)
    try:
        while True:
            if channel.recv_ready():
                output = channel.recv(4096).decode('utf-8')
                print(output, end='')
            if channel.recv_stderr_ready():
                error = channel.recv_stderr(4096).decode('utf-8')
                print(f"ERROR: {error}", end='')
            time.sleep(0.1)
    except:
        pass

    print("\n\n" + "=" * 60)
    print("如果看到 'Application startup complete',说明服务可以正常启动")
    print("现在在后台启动服务...")
    print("=" * 60)

    # 后台启动
    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &", get_pty=True)

    time.sleep(15)

    # 验证
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
    ps_output = stdout.read().decode('utf-8')
    print("\n进程:")
    print(ps_output if ps_output else "⚠️  未找到进程")

    print("\nAPI测试:")
    stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
    print(stdout.read().decode('utf-8'))

    print("\n日志:")
    stdin, stdout, stderr = ssh.exec_command(f"cat {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
    print(stdout.read().decode('utf-8'))

    print("\n✅ 测试完成")
    print(f"如果服务正常,访问: http://{SERVER}/health")

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
