#!/usr/bin/env python3
"""配置防火墙允许端口 80"""

import paramiko
import time

SERVER = "175.178.203.220"
USERNAME = "ubuntu"
PASSWORD = "Fdxlaq999"
PORT = 22

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print("连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    print("=" * 70)
    print("配置防火墙")
    print("=" * 70)

    # 1. 检查 ufw 状态
    print("\n[1] 检查 ufw (防火墙) 状态:")
    stdin, stdout, stderr = ssh.exec_command("sudo ufw status verbose", get_pty=True)
    ufw_status = stdout.read().decode('utf-8')
    print(ufw_status)

    # 2. 如果 ufw 启用,添加端口 80 规则
    if "Status: active" in ufw_status:
        print("\n[2] UFW 已启用,添加端口 80 规则...")

        # 允许端口 80
        stdin, stdout, stderr = ssh.exec_command("sudo ufw allow 80/tcp", get_pty=True)
        result = stdout.read().decode('utf-8')
        print(result)

        # 允许端口 22 (SSH) 确保不会断开
        stdin, stdout, stderr = ssh.exec_command("sudo ufw allow 22/tcp", get_pty=True)
        result = stdout.read().decode('utf-8')
        print(result)

        # 重新加载 ufw
        stdin, stdout, stderr = ssh.exec_command("sudo ufw reload", get_pty=True)
        result = stdout.read().decode('utf-8')
        print(result)

        print("\n✅ 防火墙规则已更新")
    else:
        print("\n✅ UFW 未启用,无需配置")

    # 3. 检查 iptables
    print("\n[3] 检查 iptables 规则:")
    stdin, stdout, stderr = ssh.exec_command("sudo iptables -L -n | grep -E '(80|ACCEPT|DROP|REJECT)'", get_pty=True)
    iptables_output = stdout.read().decode('utf-8')

    if iptables_output.strip():
        print(iptables_output)
    else:
        print("未发现相关的 iptables 规则")

    # 4. 检查端口监听
    print("\n[4] 检查端口监听:")
    stdin, stdout, stderr = ssh.exec_command("sudo netstat -tlnp | grep ':80'", get_pty=True)
    netstat_output = stdout.read().decode('utf-8')

    if netstat_output.strip():
        print(f"✅ 端口 80 正在监听:")
        print(netstat_output)
    else:
        print("⚠️  端口 80 未监听")

    # 5. 测试本地连接
    print("\n[5] 从服务器本地测试 API:")
    stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/health", get_pty=True)
    api_response = stdout.read().decode('utf-8')

    if api_response and "{" in api_response:
        print(f"✅ 本地连接成功: {api_response}")
    else:
        print(f"⚠️  本地连接失败: {api_response}")

    # 6. 测试外部连接
    print("\n[6] 从服务器测试外部IP访问:")
    stdin, stdout, stderr = ssh.exec_command(f"curl -s http://{SERVER}/health", get_pty=True)
    external_response = stdout.read().decode('utf-8')

    if external_response and "{" in external_response:
        print(f"✅ 外部连接成功: {external_response}")
    else:
        print(f"⚠️  外部连接可能受限: {external_response}")

    print("\n" + "=" * 70)
    print("重要提示")
    print("=" * 70)
    print("""
如果从外部仍无法访问,可能需要在云服务商控制台配置安全组/防火墙:

1. 登录云服务商控制台 (腾讯云/阿里云/AWS 等)
2. 找到该服务器的安全组配置
3. 添加入站规则:
   - 协议: TCP
   - 端口: 80
   - 来源: 0.0.0.0/0 (所有IP)

4. 保存规则后,即可从外部访问

测试访问:
  - http://{SERVER}/health
  - http://{SERVER}/docs
    """)

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
