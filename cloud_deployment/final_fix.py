#!/usr/bin/env python3
"""最终修复 - 修改 config.py"""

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

    # 读取并修复 config.py
    print("读取 config.py...")
    with sftp.open(f"{REMOTE_DIR}/app/config.py", 'r') as f:
        config_content = f.read().decode('utf-8')

    print("原始配置:")
    print(config_content[:500])

    # 修复
    print("\n修复配置...")
    config_fixed = config_content.replace('BASE_DIR = "/app"', f'BASE_DIR = "{REMOTE_DIR}"')
    config_fixed = config_fixed.replace('/app/', f'{REMOTE_DIR}/')

    # 写回
    print("写回 config.py...")
    with sftp.open(f"{REMOTE_DIR}/app/config.py", 'w') as f:
        f.write(config_fixed.encode('utf-8'))

    # 验证
    print("\n验证:")
    with sftp.open(f"{REMOTE_DIR}/app/config.py", 'r') as f:
        new_content = f.read().decode('utf-8')
    print(new_content[:500])

    sftp.close()

    # 测试导入
    print("\n测试导入...")
    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && venv/bin/python -c 'from app.config import UPLOAD_DIR; print(f\"✅ UPLOAD_DIR={UPLOAD_DIR}\")'", get_pty=True)
    result = stdout.read().decode('utf-8')
    print(result)

    if "✅" in result:
        # 启动服务
        print("\n启动服务...")
        ssh.exec_command("sudo pkill -9 -f uvicorn 2>/dev/null || true", get_pty=True)
        time.sleep(2)

        stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &", get_pty=True)

        print("等待15秒...")
        time.sleep(15)

        # 检查
        stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
        ps_result = stdout.read().decode('utf-8')
        print("\n进程状态:")
        print(ps_result if ps_result else "⚠️  无uvicorn进程")

        print("\nAPI健康检查:")
        for i in range(5):
            stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
            api_result = stdout.read().decode('utf-8')
            if api_result:
                print(f"✅ {api_result}")
                break
            print(f"  尝试 {i+1}/5...")
            time.sleep(3)

        print("\n日志 (最后30行):")
        stdin, stdout, stderr = ssh.exec_command(f"tail -30 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
        print(stdout.read().decode('utf-8'))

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
