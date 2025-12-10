#!/usr/bin/env python3
"""完整部署 - 安装所有依赖并启动服务"""

import paramiko
import time

SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22
REMOTE_DIR = "/home/ubuntu/video-app"

def execute_command(ssh, command, print_output=True, description=""):
    """执行命令并显示输出"""
    if description:
        print(f"\n{description}")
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
    print("=" * 70)
    print("完整部署脚本 - 视频反查重系统")
    print("=" * 70)

    print("\n连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    # 1. 安装所有 Python 依赖
    print("=" * 70)
    print("步骤 1/5: 安装所有 Python 依赖")
    print("=" * 70)

    # 只安装核心依赖，避免复杂的依赖
    core_packages = [
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "python-multipart==0.0.6",
        "requests==2.31.0",
        "aiofiles",
    ]

    for pkg in core_packages:
        execute_command(ssh, f"cd {REMOTE_DIR} && venv/bin/pip install {pkg} -i https://pypi.tuna.tsinghua.edu.cn/simple",
                       print_output=False, description=f"安装 {pkg}...")

    # 2. 确保目录权限
    print("\n" + "=" * 70)
    print("步骤 2/5: 设置目录权限")
    print("=" * 70)
    execute_command(ssh, f"cd {REMOTE_DIR} && mkdir -p temp_uploads processed_videos logs && chmod -R 777 temp_uploads processed_videos logs")

    # 3. 创建简化的启动脚本
    print("\n" + "=" * 70)
    print("步骤 3/5: 创建启动脚本")
    print("=" * 70)

    start_script = f"""#!/bin/bash
cd {REMOTE_DIR}
export BASE_DIR={REMOTE_DIR}
exec venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80
"""

    sftp = ssh.open_sftp()
    with sftp.open(f"{REMOTE_DIR}/start_api.sh", 'w') as f:
        f.write(start_script.encode('utf-8'))
    sftp.close()

    execute_command(ssh, f"chmod +x {REMOTE_DIR}/start_api.sh")
    print("✅ 启动脚本已创建")

    # 4. 停止现有服务
    print("\n" + "=" * 70)
    print("步骤 4/5: 停止现有服务")
    print("=" * 70)
    execute_command(ssh, "sudo pkill -9 -f uvicorn 2>/dev/null || true")
    time.sleep(3)

    # 5. 启动服务
    print("\n" + "=" * 70)
    print("步骤 5/5: 启动服务")
    print("=" * 70)

    execute_command(ssh, f"cd {REMOTE_DIR} && nohup sudo bash start_api.sh > logs/api.log 2>&1 &")

    print("\n等待20秒让服务完全启动...")
    for i in range(20, 0, -1):
        print(f"  {i} 秒...", end='\r')
        time.sleep(1)
    print("\n")

    # 6. 验证部署
    print("=" * 70)
    print("验证部署")
    print("=" * 70)

    print("\n[1] 检查进程:")
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
    ps_output = stdout.read().decode('utf-8')
    if ps_output:
        print(f"✅ Uvicorn 进程运行中")
        print(ps_output)
    else:
        print("⚠️  未找到 uvicorn 进程")

    print("\n[2] API 健康检查:")
    success = False
    for i in range(10):
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
        api_response = stdout.read().decode('utf-8')

        if api_response and "{" in api_response:
            print(f"✅ API 响应正常: {api_response}")
            success = True
            break
        else:
            print(f"  尝试 {i+1}/10... (等待2秒)")
            time.sleep(2)

    print("\n[3] 查看日志 (最后50行):")
    stdin, stdout, stderr = ssh.exec_command(f"tail -50 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
    log_output = stdout.read().decode('utf-8')
    if log_output and "cannot open" not in log_output:
        print(log_output)
    else:
        print("⚠️  日志文件为空或不存在")

    # 最终结果
    print("\n" + "=" * 70)
    if success:
        print("✅✅✅ 部署成功! ✅✅✅")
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
  - 重启服务: ssh {USERNAME}@{SERVER} 'sudo pkill -9 uvicorn && cd {REMOTE_DIR} && nohup sudo bash start_api.sh > logs/api.log 2>&1 &'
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
