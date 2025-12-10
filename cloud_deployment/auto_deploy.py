#!/usr/bin/env python3
"""
自动部署脚本 - 使用 paramiko 进行 SSH 连接和部署
"""

import paramiko
import sys
import time
import os

# 服务器配置
SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22
REMOTE_DIR = "/home/ubuntu/video-app"

def print_section(title):
    """打印分隔符"""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60 + "\n")

def execute_command(ssh, command, description=""):
    """执行 SSH 命令并显示输出"""
    if description:
        print(f">>> {description}")
    print(f"$ {command}")

    stdin, stdout, stderr = ssh.exec_command(command)
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')

    if output:
        print(output)
    if error and "warning" not in error.lower():
        print(f"错误: {error}")

    return stdout.channel.recv_exit_status() == 0

def main():
    print_section("视频反查重系统 - 云服务器自动部署")

    # 创建 SSH 客户端
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        # 连接服务器
        print_section("步骤 1/7: 连接到云服务器")
        print(f"连接到 {USERNAME}@{SERVER}...")
        ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
        print("✅ 连接成功!\n")

        # 检查系统环境
        print_section("步骤 2/7: 检查系统环境")
        execute_command(ssh, "uname -a", "系统信息")
        execute_command(ssh, "df -h | grep -E 'Filesystem|/$'", "磁盘空间")
        execute_command(ssh, "free -h", "内存状态")

        # 检查 Docker
        print_section("步骤 3/7: 检查 Docker")
        has_docker = execute_command(ssh, "docker --version 2>&1")

        if not has_docker:
            print("Docker 未安装，正在安装...")
            execute_command(ssh, "curl -fsSL https://get.docker.com -o get-docker.sh && sudo sh get-docker.sh && sudo usermod -aG docker ubuntu", "安装 Docker")
            print("⏳ Docker 安装完成，重新连接...")
            ssh.close()
            time.sleep(2)
            ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
        else:
            print("✅ Docker 已安装")

        # 检查 Docker Compose
        has_compose = execute_command(ssh, "docker-compose --version 2>&1")
        if not has_compose:
            print("安装 Docker Compose...")
            execute_command(ssh, 'sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose && sudo chmod +x /usr/local/bin/docker-compose', "安装 Docker Compose")
        else:
            print("✅ Docker Compose 已安装")

        # 创建目录
        print_section("步骤 4/7: 准备部署目录")
        execute_command(ssh, f"mkdir -p {REMOTE_DIR}", "创建应用目录")

        # 上传文件
        print_section("步骤 5/7: 上传部署文件")
        sftp = ssh.open_sftp()

        local_package = "deploy-package.tar.gz"
        remote_package = f"{REMOTE_DIR}/deploy-package.tar.gz"

        print(f"上传 {local_package} -> {remote_package}")
        sftp.put(local_package, remote_package)
        print("✅ 上传完成")

        sftp.close()

        # 解压和部署
        print_section("步骤 6/7: 解压并部署")
        execute_command(ssh, f"cd {REMOTE_DIR} && tar -xzf deploy-package.tar.gz", "解压文件")
        execute_command(ssh, f"cd {REMOTE_DIR} && chmod +x cloud_deployment/deploy.sh", "设置权限")

        # 修改部署脚本为适配 Ubuntu 用户
        print("调整部署配置...")
        execute_command(ssh, f"cd {REMOTE_DIR} && sed -i 's|APP_DIR=\"/root/video-app\"|APP_DIR=\"{REMOTE_DIR}\"|g' cloud_deployment/deploy.sh", "更新路径")
        execute_command(ssh, f"cd {REMOTE_DIR} && sed -i 's|apt-get|sudo apt-get|g' cloud_deployment/deploy.sh", "添加 sudo")
        execute_command(ssh, f"cd {REMOTE_DIR} && sed -i 's|systemctl|sudo systemctl|g' cloud_deployment/deploy.sh", "添加 sudo")

        print("\n开始执行部署脚本...")
        print("⏳ 这可能需要几分钟，请耐心等待...\n")

        # 执行部署（使用 sudo）
        stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && sudo bash cloud_deployment/deploy.sh", get_pty=True)

        # 实时显示输出
        while True:
            line = stdout.readline()
            if not line:
                break
            print(line.rstrip())

        # 验证部署
        print_section("步骤 7/7: 验证部署")
        execute_command(ssh, f"cd {REMOTE_DIR} && docker-compose ps", "容器状态")
        execute_command(ssh, "sleep 5 && curl -s http://localhost/health || echo '等待服务启动...'", "健康检查")

        print_section("✅ 部署完成!")
        print("访问信息:")
        print(f"  - API 地址: http://{SERVER}")
        print(f"  - 健康检查: http://{SERVER}/health")
        print(f"  - API 文档: http://{SERVER}/docs")
        print("\n管理命令:")
        print(f"  - SSH 登录: ssh {USERNAME}@{SERVER}")
        print(f"  - 查看日志: cd {REMOTE_DIR} && docker-compose logs -f")
        print(f"  - 重启服务: cd {REMOTE_DIR} && docker-compose restart")

    except paramiko.AuthenticationException:
        print("❌ 认证失败，请检查用户名和密码")
        sys.exit(1)
    except paramiko.SSHException as e:
        print(f"❌ SSH 连接错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 部署失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        ssh.close()

if __name__ == "__main__":
    # 切换到脚本所在目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
