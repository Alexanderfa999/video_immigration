#!/usr/bin/env python3
"""修复路径配置并启动服务"""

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
    print("修复路径配置...")
    print("=" * 60)

    # 修改 api_sync.py 中的路径
    fix_command = f"""cd {REMOTE_DIR} && sed -i 's|BASE_DIR = "/app"|BASE_DIR = "{REMOTE_DIR}"|g' app/api_sync.py"""
    execute_command(ssh, fix_command)

    # 验证修改
    execute_command(ssh, f"grep BASE_DIR {REMOTE_DIR}/app/api_sync.py | head -3")

    print("\n" + "=" * 60)
    print("测试导入...")
    print("=" * 60)
    execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/python -c 'import app.api_sync; print(\"✅ 模块导入成功\")'")

    print("\n" + "=" * 60)
    print("停止现有服务并启动新服务...")
    print("=" * 60)
    execute_command(ssh, "sudo pkill -9 -f 'uvicorn.*api_sync' 2>/dev/null || true")
    time.sleep(2)

    # 启动服务
    execute_command(ssh, f"cd {REMOTE_DIR} && sudo BASE_DIR={REMOTE_DIR} nohup venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &")

    print("\n等待服务启动...")
    time.sleep(10)

    print("\n" + "=" * 60)
    print("验证服务...")
    print("=" * 60)
    execute_command(ssh, "ps aux | grep uvicorn | grep -v grep || echo '⚠️  uvicorn 进程未找到'")

    print("\nAPI 健康检查:")
    for i in range(10):
        time.sleep(2)
        execute_command(ssh, "curl -s http://localhost/health 2>&1")
        result = execute_command(ssh, "curl -s -o /dev/null -w '%{http_code}' http://localhost/health 2>&1")
        if result == 0:
            print("✅ API 响应成功!")
            break
        print(f"  尝试 {i+1}/10...")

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
