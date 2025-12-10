#!/usr/bin/env python3
"""使用 systemd 设置服务"""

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
    print("使用 systemd 设置服务")
    print("=" * 70)

    # 1. 创建 systemd 服务文件
    print("\n[1] 创建 systemd 服务文件...")

    service_content = f"""[Unit]
Description=Video Anti-Detection API Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={REMOTE_DIR}
Environment="BASE_DIR={REMOTE_DIR}"
Environment="UPLOAD_DIR={REMOTE_DIR}/temp_uploads"
Environment="PROCESSED_DIR={REMOTE_DIR}/processed_videos"
ExecStart={REMOTE_DIR}/venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80
Restart=always
RestartSec=10
StandardOutput=append:{REMOTE_DIR}/logs/api.log
StandardError=append:{REMOTE_DIR}/logs/api.log

[Install]
WantedBy=multi-user.target
"""

    sftp = ssh.open_sftp()
    with sftp.open('/tmp/video-api.service', 'w') as f:
        f.write(service_content)
    sftp.close()

    # 移动到 systemd 目录
    stdin, stdout, stderr = ssh.exec_command(
        "sudo mv /tmp/video-api.service /etc/systemd/system/video-api.service && sudo chmod 644 /etc/systemd/system/video-api.service",
        get_pty=True
    )
    stdout.read()
    print("✅ systemd 服务文件已创建")

    # 2. 重新加载 systemd
    print("\n[2] 重新加载 systemd...")
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl daemon-reload", get_pty=True)
    stdout.read()
    print("✅ systemd 已重新加载")

    # 3. 停止现有进程
    print("\n[3] 停止现有进程...")
    stdin, stdout, stderr = ssh.exec_command("sudo pkill -9 -f uvicorn && sudo systemctl stop video-api", get_pty=True)
    stdout.read()
    time.sleep(3)
    print("✅ 已停止")

    # 4. 启动服务
    print("\n[4] 启动服务...")
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl start video-api", get_pty=True)
    result = stdout.read().decode('utf-8')
    print(result if result.strip() else "✅ 服务已启动")

    # 5. 启用开机自启
    print("\n[5] 启用开机自启...")
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl enable video-api", get_pty=True)
    result = stdout.read().decode('utf-8')
    print(result if "Created symlink" in result else "✅ 已启用开机自启")

    # 6. 等待服务启动
    print("\n[6] 等待服务启动...")
    time.sleep(10)

    # 7. 验证部署
    print("\n" + "=" * 70)
    print("验证部署")
    print("=" * 70)

    # 服务状态
    print("\n[1] 服务状态:")
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl status video-api | head -20", get_pty=True)
    status_output = stdout.read().decode('utf-8')
    print(status_output)

    # 进程状态
    print("\n[2] 进程状态:")
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
    ps_result = stdout.read().decode('utf-8')

    if ps_result:
        print(f"✅ Uvicorn 进程运行中")
        print(ps_result)
    else:
        print("⚠️  未找到 uvicorn 进程")

    # API 健康检查
    print("\n[3] API 健康检查:")
    success = False

    for attempt in range(10):
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
        api_response = stdout.read().decode('utf-8')

        if api_response and "{" in api_response:
            print(f"✅ API 响应: {api_response}")
            success = True
            break
        else:
            print(f"  尝试 {attempt + 1}/10... (等待2秒)")
            time.sleep(2)

    # 查看日志
    print("\n[4] 日志 (最后 50 行):")
    stdin, stdout, stderr = ssh.exec_command(f"tail -50 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
    log_output = stdout.read().decode('utf-8')

    if log_output and "cannot open" not in log_output:
        print(log_output)
    else:
        print("⚠️  日志文件为空或不存在")
        # 尝试从 journalctl 获取日志
        print("\n尝试从 journalctl 获取日志...")
        stdin, stdout, stderr = ssh.exec_command("sudo journalctl -u video-api -n 50 --no-pager", get_pty=True)
        journal_output = stdout.read().decode('utf-8')
        if journal_output:
            print(journal_output)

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
  - 查看状态: ssh {USERNAME}@{SERVER} 'sudo systemctl status video-api'
  - 查看日志: ssh {USERNAME}@{SERVER} 'sudo journalctl -u video-api -f'
  - 重启服务: ssh {USERNAME}@{SERVER} 'sudo systemctl restart video-api'
  - 停止服务: ssh {USERNAME}@{SERVER} 'sudo systemctl stop video-api'
  - 启动服务: ssh {USERNAME}@{SERVER} 'sudo systemctl start video-api'

Flutter 应用配置:
  - baseUrl: http://{SERVER}
""")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
