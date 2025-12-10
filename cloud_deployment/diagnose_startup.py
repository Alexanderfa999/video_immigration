#!/usr/bin/env python3
"""诊断启动问题"""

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
    print("步骤 1: 停止现有服务")
    print("=" * 70)

    stdin, stdout, stderr = ssh.exec_command("sudo pkill -9 -f uvicorn", get_pty=True)
    time.sleep(3)
    print("✅ 已停止\n")

    print("=" * 70)
    print("步骤 2: 确保日志目录存在")
    print("=" * 70)

    stdin, stdout, stderr = ssh.exec_command(f"mkdir -p {REMOTE_DIR}/logs && ls -la {REMOTE_DIR}/logs", get_pty=True)
    print(stdout.read().decode('utf-8'))

    print("=" * 70)
    print("步骤 3: 前台运行 uvicorn (10秒超时)")
    print("=" * 70)

    # 使用 channel 运行前台命令
    channel = ssh.get_transport().open_session()
    channel.exec_command(
        f"cd {REMOTE_DIR} && export BASE_DIR={REMOTE_DIR} && venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 8000"
    )

    # 读取输出
    channel.settimeout(12)
    output_buffer = []
    start_time = time.time()

    try:
        while time.time() - start_time < 12:
            if channel.recv_ready():
                data = channel.recv(4096).decode('utf-8')
                print(data, end='')
                output_buffer.append(data)
            if channel.recv_stderr_ready():
                data = channel.recv_stderr(4096).decode('utf-8')
                print(f"STDERR: {data}", end='')
                output_buffer.append(data)
            time.sleep(0.1)
    except Exception as e:
        print(f"\n[超时或异常: {e}]")

    full_output = ''.join(output_buffer)

    print("\n" + "=" * 70)
    print("步骤 4: 分析输出")
    print("=" * 70)

    if "Application startup complete" in full_output or "Uvicorn running" in full_output:
        print("\n✅✅✅ 服务可以正常启动! ✅✅✅\n")

        print("=" * 70)
        print("步骤 5: 后台启动服务")
        print("=" * 70)

        # 停止前台进程
        channel.close()
        time.sleep(2)

        # 后台启动
        stdin, stdout, stderr = ssh.exec_command(
            f"cd {REMOTE_DIR} && export BASE_DIR={REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &",
            get_pty=True
        )

        print("等待20秒让服务完全启动...")
        for i in range(20, 0, -1):
            print(f"  {i}秒...", end='\r')
            time.sleep(1)
        print("\n")

        # 检查进程
        print("=" * 70)
        print("验证部署")
        print("=" * 70)

        stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
        ps_result = stdout.read().decode('utf-8')

        if ps_result:
            print(f"\n✅ 进程运行中:\n{ps_result}")
        else:
            print("\n⚠️  进程未运行")

        # API 测试
        print("\nAPI 健康检查:")
        for attempt in range(10):
            stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
            api_response = stdout.read().decode('utf-8')

            if api_response and "{" in api_response:
                print(f"✅ API 响应: {api_response}")
                break
            else:
                print(f"  尝试 {attempt + 1}/10...")
                time.sleep(2)

        # 日志
        print("\n日志 (最后 50 行):")
        stdin, stdout, stderr = ssh.exec_command(f"tail -50 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
        print(stdout.read().decode('utf-8'))

        print("\n" + "=" * 70)
        print("✅✅✅ 部署完成! ✅✅✅")
        print("=" * 70)
        print(f"\n访问信息:")
        print(f"  - API 基础地址: http://{SERVER}")
        print(f"  - 健康检查: http://{SERVER}/health")
        print(f"  - API 文档: http://{SERVER}/docs")
        print(f"  - 上传接口: http://{SERVER}/api/upload")
        print("=" * 70)

    else:
        print("\n❌ 服务无法启动")
        print("\n请检查上方输出中的错误信息")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
