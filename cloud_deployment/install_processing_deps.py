#!/usr/bin/env python3
"""安装视频处理所需的所有依赖"""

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
    print("安装视频处理所需的 Python 依赖")
    print("=" * 70)

    # 视频处理需要的依赖包
    packages = [
        "numpy",
        "opencv-python-headless",  # headless 版本不需要 GUI
        "Pillow",
        "scikit-learn",
    ]

    for pkg in packages:
        print(f"\n[安装] {pkg}...")
        print("-" * 70)

        stdin, stdout, stderr = ssh.exec_command(
            f"cd {REMOTE_DIR} && venv/bin/pip install {pkg} -i https://pypi.tuna.tsinghua.edu.cn/simple",
            get_pty=True
        )

        # 实时显示输出
        while True:
            line = stdout.readline()
            if not line:
                break
            # 只显示重要信息
            if any(keyword in line for keyword in ["Successfully installed", "Requirement already satisfied", "Collecting", "ERROR", "error"]):
                print(f"  {line.strip()}")

        print(f"✅ {pkg} 安装完成")

    # 验证安装
    print("\n" + "=" * 70)
    print("验证安装")
    print("=" * 70)

    test_imports = [
        ("numpy", "import numpy; print(f'numpy {numpy.__version__}')"),
        ("opencv", "import cv2; print(f'opencv {cv2.__version__}')"),
        ("PIL", "from PIL import Image; print(f'Pillow {Image.__version__}')"),
        ("sklearn", "import sklearn; print(f'scikit-learn {sklearn.__version__}')"),
    ]

    all_success = True

    for name, import_cmd in test_imports:
        stdin, stdout, stderr = ssh.exec_command(
            f"cd {REMOTE_DIR} && venv/bin/python -c \"{import_cmd}\" 2>&1",
            get_pty=True
        )
        result = stdout.read().decode('utf-8').strip()

        if "Traceback" in result or "Error" in result:
            print(f"❌ {name}: 导入失败")
            print(f"   {result}")
            all_success = False
        else:
            print(f"✅ {name}: {result}")

    # 重启服务以加载新的依赖
    if all_success:
        print("\n" + "=" * 70)
        print("重启服务")
        print("=" * 70)

        stdin, stdout, stderr = ssh.exec_command("sudo systemctl restart video-api", get_pty=True)
        stdout.read()

        print("等待10秒让服务重启...")
        time.sleep(10)

        # 检查服务状态
        stdin, stdout, stderr = ssh.exec_command("sudo systemctl is-active video-api", get_pty=True)
        is_active = stdout.read().decode('utf-8').strip()

        if is_active == "active":
            print("✅ 服务重启成功")
        else:
            print(f"⚠️  服务状态: {is_active}")

        # API 健康检查
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
        health = stdout.read().decode('utf-8').strip()
        print(f"\nAPI 健康检查: {health}")

    print("\n" + "=" * 70)
    if all_success:
        print("✅ 所有依赖安装成功,服务已重启")
    else:
        print("⚠️  部分依赖安装失败,请检查上方错误信息")
    print("=" * 70)

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
