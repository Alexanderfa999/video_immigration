#!/usr/bin/env python3
"""快速修复 - 测试导入并安装缺失的依赖"""

import paramiko
import time
import re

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

    # 测试导入 app.api_sync
    print("=" * 60)
    print("测试导入 app.api_sync...")
    print("=" * 60)

    stdin, stdout, stderr = ssh.exec_command(
        f"cd {REMOTE_DIR} && venv/bin/python -c 'import app.api_sync' 2>&1",
        get_pty=True
    )

    output = stdout.read().decode('utf-8')
    print(output)

    # 检查是否有 ModuleNotFoundError
    if "ModuleNotFoundError" in output or "No module named" in output:
        print("\n❌ 发现缺失的模块\n")

        # 提取模块名
        modules = re.findall(r"No module named '([^']+)'", output)
        print(f"缺失模块: {modules}\n")

        if modules:
            # 安装缺失的模块
            for module in modules[:3]:  # 只安装前3个
                print(f"安装 {module}...")
                stdin, stdout, stderr = ssh.exec_command(
                    f"cd {REMOTE_DIR} && venv/bin/pip install {module} -i https://pypi.tuna.tsinghua.edu.cn/simple 2>&1 | tail -10",
                    get_pty=True
                )
                time.sleep(5)
                result = stdout.read().decode('utf-8')
                if "Successfully installed" in result:
                    print(f"✅ {module} 安装成功")
                else:
                    print(f"安装输出: {result[-500:]}")

    elif "ImportError" in output:
        print("\n❌ 导入错误")
        print(output)

    elif output.strip() == "":
        print("\n✅ 导入成功,没有错误!")

        # 尝试启动服务
        print("\n" + "=" * 60)
        print("尝试启动服务...")
        print("=" * 60)

        # 停止现有服务
        ssh.exec_command("sudo pkill -9 -f uvicorn", get_pty=True)
        time.sleep(2)

        # 启动
        stdin, stdout, stderr = ssh.exec_command(
            f"cd {REMOTE_DIR} && nohup sudo venv/bin/uvicorn app.api_sync:app --host 0.0.0.0 --port 80 > logs/api.log 2>&1 &",
            get_pty=True
        )

        print("等待15秒...")
        time.sleep(15)

        # 检查
        stdin, stdout, stderr = ssh.exec_command("ps aux | grep uvicorn | grep -v grep", get_pty=True)
        ps_out = stdout.read().decode('utf-8')

        if ps_out:
            print(f"\n✅ 服务已启动:\n{ps_out}")

            # 测试API
            stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
            api_result = stdout.read().decode('utf-8')
            print(f"\nAPI 响应: {api_result}")

        else:
            print("\n⚠️  服务未启动,查看日志:")
            stdin, stdout, stderr = ssh.exec_command(f"tail -30 {REMOTE_DIR}/logs/api.log", get_pty=True)
            print(stdout.read().decode('utf-8'))
    else:
        print("\n⚠️  未知输出")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
