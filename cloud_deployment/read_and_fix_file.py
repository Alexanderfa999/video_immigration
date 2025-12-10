#!/usr/bin/env python3
"""读取文件,修复并重新上传"""

import paramiko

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

    # 读取文件
    print("读取 api_sync.py...")
    sftp = ssh.open_sftp()
    with sftp.open(f"{REMOTE_DIR}/app/api_sync.py", 'r') as f:
        content = f.read().decode('utf-8')

    print("原始 BASE_DIR 配置:")
    for line in content.split('\n')[:20]:
        if 'BASE_DIR' in line or 'UPLOAD_DIR' in line or 'PROCESSED_DIR' in line:
            print(f"  {line}")

    # 修复路径
    print("\n修复路径配置...")
    content_fixed = content.replace('BASE_DIR = "/app"', f'BASE_DIR = "{REMOTE_DIR}"')
    content_fixed = content_fixed.replace('/app/', f'{REMOTE_DIR}/')

    # 写回文件
    print("写回文件...")
    with sftp.open(f"{REMOTE_DIR}/app/api_sync.py", 'w') as f:
        f.write(content_fixed.encode('utf-8'))

    # 验证
    print("\n验证修改:")
    with sftp.open(f"{REMOTE_DIR}/app/api_sync.py", 'r') as f:
        content_new = f.read().decode('utf-8')

    for line in content_new.split('\n')[:20]:
        if 'BASE_DIR' in line or 'UPLOAD_DIR' in line or 'PROCESSED_DIR' in line:
            print(f"  {line}")

    sftp.close()

    # 测试导入
    print("\n测试模块导入...")
    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && venv/bin/python -c 'import app.api_sync; print(\"✅ 成功\")'", get_pty=True)
    print(stdout.read().decode('utf-8'))

    # 启动服务
    print("\n启动服务...")
    ssh.exec_command("sudo pkill -9 -f uvicorn 2>/dev/null || true", get_pty=True)
    import time
    time.sleep(2)

    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &", get_pty=True)

    print("等待10秒...")
    time.sleep(10)

    # 检查
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
    print("\n进程状态:")
    print(stdout.read().decode('utf-8'))

    stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
    print("\nAPI响应:")
    print(stdout.read().decode('utf-8'))

    stdin, stdout, stderr = ssh.exec_command(f"tail -30 {REMOTE_DIR}/logs/api.log", get_pty=True)
    print("\n日志:")
    print(stdout.read().decode('utf-8'))

    print("\n✅ 完成!")
    print(f"访问: http://{SERVER}/health")

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
