#!/usr/bin/env python3
"""调试启动问题"""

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

    print("=" * 70)
    print("调试启动问题")
    print("=" * 70)

    # 1. 检查启动脚本
    print("\n[1] 检查启动脚本内容:")
    stdin, stdout, stderr = ssh.exec_command(f"cat {REMOTE_DIR}/start_api.sh", get_pty=True)
    print(stdout.read().decode('utf-8'))

    # 2. 直接前台运行查看错误
    print("\n[2] 前台运行 uvicorn (会在15秒后超时):")
    print("-" * 70)

    channel = ssh.get_transport().open_session()
    channel.exec_command(f"cd {REMOTE_DIR} && export BASE_DIR={REMOTE_DIR} && venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 8000")

    channel.settimeout(15)
    output_lines = []
    try:
        while True:
            if channel.recv_ready():
                data = channel.recv(4096).decode('utf-8')
                print(data, end='')
                output_lines.append(data)
            if channel.recv_stderr_ready():
                data = channel.recv_stderr(4096).decode('utf-8')
                print(f"STDERR: {data}", end='')
                output_lines.append(data)
            time.sleep(0.1)
    except:
        pass

    print("\n" + "-" * 70)

    # 检查输出中是否有成功标志
    full_output = ''.join(output_lines)
    if "Application startup complete" in full_output:
        print("\n✅ 应用可以正常启动!")
        print("\n现在尝试在后台启动...")

        # 后台启动
        stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && export BASE_DIR={REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &", get_pty=True)

        time.sleep(10)

        # 验证
        print("\n验证后台服务:")
        stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
        ps_out = stdout.read().decode('utf-8')
        if ps_out:
            print(f"✅ 进程运行中:\n{ps_out}")
        else:
            print("⚠️  进程未运行")

        print("\nAPI 测试:")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
        print(stdout.read().decode('utf-8'))

        print("\n日志:")
        stdin, stdout, stderr = ssh.exec_command(f"cat {REMOTE_DIR}/logs/api.log", get_pty=True)
        print(stdout.read().decode('utf-8'))

    elif "Error" in full_output or "Traceback" in full_output:
        print("\n❌ 发现错误，需要修复")

        # 检查是否缺少依赖
        if "ModuleNotFoundError" in full_output or "ImportError" in full_output:
            print("\n缺少 Python 模块，需要安装更多依赖")
            print("\n尝试安装缺少的模块...")

            # 提取缺少的模块
            if "No module named" in full_output:
                import re
                modules = re.findall(r"No module named '(\w+)'", full_output)
                print(f"缺少的模块: {modules}")

                for module in modules:
                    print(f"\n安装 {module}...")
                    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && venv/bin/pip install {module} -i https://pypi.tuna.tsinghua.edu.cn/simple", get_pty=True)
                    # 等待安装
                    while True:
                        line = stdout.readline()
                        if not line:
                            break
                        if "Successfully installed" in line:
                            print(f"✅ {line.strip()}")
                            break

    else:
        print("\n⚠️  未检测到明确的启动或错误信息")

    print("\n" + "=" * 70)
    print("调试完成")
    print("=" * 70)

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
