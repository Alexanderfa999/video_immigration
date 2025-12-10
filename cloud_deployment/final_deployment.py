#!/usr/bin/env python3
"""最终部署 - 在端口 80 启动服务"""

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
    print("最终部署 - 在端口 80 启动服务")
    print("=" * 70)

    # 1. 停止所有现有服务
    print("\n[1] 停止现有服务...")
    stdin, stdout, stderr = ssh.exec_command("sudo pkill -9 -f uvicorn", get_pty=True)
    time.sleep(3)
    print("✅ 已停止")

    # 2. 创建启动脚本
    print("\n[2] 创建启动脚本...")

    start_script = f"""#!/bin/bash
cd {REMOTE_DIR}
export BASE_DIR={REMOTE_DIR}
export UPLOAD_DIR={REMOTE_DIR}/temp_uploads
export PROCESSED_DIR={REMOTE_DIR}/processed_videos
exec venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80
"""

    sftp = ssh.open_sftp()
    with sftp.open(f"{REMOTE_DIR}/start_service.sh", 'w') as f:
        f.write(start_script)
    sftp.close()

    stdin, stdout, stderr = ssh.exec_command(f"chmod +x {REMOTE_DIR}/start_service.sh", get_pty=True)
    stdout.read()
    print("✅ 启动脚本已创建")

    # 3. 测试启动脚本（前台，10秒）
    print("\n[3] 测试启动脚本...")
    channel = ssh.get_transport().open_session()
    channel.exec_command(f"cd {REMOTE_DIR} && sudo bash start_service.sh")

    channel.settimeout(12)
    output_buffer = []
    start_time = time.time()

    try:
        while time.time() - start_time < 10:
            if channel.recv_ready():
                data = channel.recv(4096).decode('utf-8')
                print(data, end='')
                output_buffer.append(data)
            if channel.recv_stderr_ready():
                data = channel.recv_stderr(4096).decode('utf-8')
                print(data, end='')
                output_buffer.append(data)
            time.sleep(0.1)
    except:
        pass

    full_output = ''.join(output_buffer)

    if "Application startup complete" not in full_output and "Uvicorn running" not in full_output:
        print("\n❌ 启动脚本测试失败")
        print("请检查上方错误信息")
        exit(1)

    print("\n✅ 启动脚本测试成功!")
    channel.close()
    time.sleep(2)

    # 4. 后台启动服务
    print("\n[4] 后台启动服务...")

    # 停止测试进程
    stdin, stdout, stderr = ssh.exec_command("sudo pkill -9 -f uvicorn", get_pty=True)
    time.sleep(3)

    # 后台启动
    stdin, stdout, stderr = ssh.exec_command(
        f"cd {REMOTE_DIR} && nohup sudo bash start_service.sh > logs/api.log 2>&1 &",
        get_pty=True
    )

    print("等待30秒让服务完全启动...")
    for i in range(30, 0, -1):
        print(f"  {i}秒...", end='\r')
        time.sleep(1)
    print("\n")

    # 5. 验证部署
    print("=" * 70)
    print("验证部署")
    print("=" * 70)

    # 检查进程
    print("\n[1] 进程状态:")
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
    ps_result = stdout.read().decode('utf-8')

    if ps_result:
        print(f"✅ Uvicorn 进程运行中")
        print(ps_result)
    else:
        print("⚠️  未找到 uvicorn 进程")

    # API 健康检查
    print("\n[2] API 健康检查:")
    success = False

    for attempt in range(15):
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
        api_response = stdout.read().decode('utf-8')

        if api_response and "{" in api_response:
            print(f"✅ API 响应: {api_response}")
            success = True
            break
        else:
            print(f"  尝试 {attempt + 1}/15... (等待2秒)")
            time.sleep(2)

    # 查看日志
    print("\n[3] 日志 (最后 50 行):")
    stdin, stdout, stderr = ssh.exec_command(f"tail -50 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
    log_output = stdout.read().decode('utf-8')

    if log_output and "cannot open" not in log_output:
        print(log_output)
    else:
        print("⚠️  日志文件为空或不存在")

    # 最终结果
    print("\n" + "=" * 70)
    if success:
        print("✅✅✅ 部署成功! 服务运行在端口 80 ✅✅✅")
    else:
        print("⚠️  部署可能遇到问题，请查看上方日志")
    print("=" * 70)

    print(f"""
访问信息:
  - API 基础地址: http://{SERVER}
  - 健康检查: http://{SERVER}/health
  - API 文档: http://{SERVER}/docs
  - 上传接口: http://{SERVER}/api/upload

管理命令:
  - 查看日志: ssh {USERNAME}@{SERVER} 'tail -f {REMOTE_DIR}/logs/api.log'
  - 重启服务: ssh {USERNAME}@{SERVER} 'sudo pkill -9 uvicorn && cd {REMOTE_DIR} && nohup sudo bash start_service.sh > logs/api.log 2>&1 &'
  - 查看进程: ssh {USERNAME}@{SERVER} 'ps aux | grep uvicorn'

Flutter 应用配置:
  - baseUrl: http://{SERVER}
""")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
