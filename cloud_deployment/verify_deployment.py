#!/usr/bin/env python3
"""全面验证部署状态"""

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
    print("=" * 70)
    print("云服务器后端服务全面验证")
    print("=" * 70)

    print("\n[连接] 连接到服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    # 1. systemd 服务状态
    print("=" * 70)
    print("[1] systemd 服务状态")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl is-active video-api", get_pty=True)
    is_active = stdout.read().decode('utf-8').strip()

    stdin, stdout, stderr = ssh.exec_command("sudo systemctl is-enabled video-api", get_pty=True)
    is_enabled = stdout.read().decode('utf-8').strip()

    print(f"服务运行状态: {is_active}")
    print(f"开机自启状态: {is_enabled}")

    if is_active == "active":
        print("✅ 服务正在运行")
    else:
        print("❌ 服务未运行!")

    if is_enabled == "enabled":
        print("✅ 开机自启已启用")
    else:
        print("⚠️  开机自启未启用")

    # 详细状态
    print("\n详细状态:")
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl status video-api --no-pager", get_pty=True)
    status_output = stdout.read().decode('utf-8')
    print(status_output)

    # 2. 进程检查
    print("\n" + "=" * 70)
    print("[2] 进程检查")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep '[u]vicorn.*video-app'", get_pty=True)
    ps_output = stdout.read().decode('utf-8')

    if ps_output.strip():
        print("✅ Uvicorn 进程运行中:")
        print(ps_output)

        # 提取 PID
        lines = ps_output.strip().split('\n')
        for line in lines:
            parts = line.split()
            if len(parts) > 1:
                pid = parts[1]
                cpu = parts[2]
                mem = parts[3]
                print(f"\nPID: {pid}")
                print(f"CPU 使用率: {cpu}%")
                print(f"内存使用率: {mem}%")
    else:
        print("❌ 未找到 uvicorn 进程!")

    # 3. 端口监听检查
    print("\n" + "=" * 70)
    print("[3] 端口监听检查")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command("sudo netstat -tlnp | grep ':80 '", get_pty=True)
    netstat_output = stdout.read().decode('utf-8')

    if netstat_output.strip():
        print("✅ 端口 80 正在监听:")
        print(netstat_output)
    else:
        print("❌ 端口 80 未监听!")

    # 4. API 健康检查 (多次测试)
    print("\n" + "=" * 70)
    print("[4] API 健康检查 (连续 5 次测试)")
    print("=" * 70)

    success_count = 0
    for i in range(5):
        stdin, stdout, stderr = ssh.exec_command("curl -s -w '\\nHTTP_CODE:%{http_code}' http://localhost/health", get_pty=True)
        response = stdout.read().decode('utf-8')

        if '{"status":"ok"' in response and "HTTP_CODE:200" in response:
            success_count += 1
            print(f"  测试 {i+1}/5: ✅ 成功 - {response.split('HTTP_CODE:')[0].strip()}")
        else:
            print(f"  测试 {i+1}/5: ❌ 失败 - {response}")

        if i < 4:
            time.sleep(1)

    print(f"\n成功率: {success_count}/5")
    if success_count == 5:
        print("✅ API 响应完全正常")
    elif success_count > 0:
        print("⚠️  API 响应不稳定")
    else:
        print("❌ API 无响应")

    # 5. 测试其他端点
    print("\n" + "=" * 70)
    print("[5] 测试其他 API 端点")
    print("=" * 70)

    # 测试 docs
    stdin, stdout, stderr = ssh.exec_command("curl -s -o /dev/null -w 'HTTP_CODE:%{http_code}' http://localhost/docs", get_pty=True)
    docs_response = stdout.read().decode('utf-8')
    if "200" in docs_response:
        print("✅ /docs 端点正常")
    else:
        print(f"⚠️  /docs 端点响应: {docs_response}")

    # 测试 openapi.json
    stdin, stdout, stderr = ssh.exec_command("curl -s -o /dev/null -w 'HTTP_CODE:%{http_code}' http://localhost/openapi.json", get_pty=True)
    openapi_response = stdout.read().decode('utf-8')
    if "200" in openapi_response:
        print("✅ /openapi.json 端点正常")
    else:
        print(f"⚠️  /openapi.json 端点响应: {openapi_response}")

    # 6. 日志检查
    print("\n" + "=" * 70)
    print("[6] 最新日志 (最后 20 行)")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command(f"tail -20 {REMOTE_DIR}/logs/api.log 2>&1", get_pty=True)
    log_output = stdout.read().decode('utf-8')

    if log_output and "cannot open" not in log_output:
        print(log_output)
    else:
        # 尝试从 journalctl 获取
        stdin, stdout, stderr = ssh.exec_command("sudo journalctl -u video-api -n 20 --no-pager", get_pty=True)
        journal_output = stdout.read().decode('utf-8')
        print(journal_output)

    # 7. 磁盘空间检查
    print("\n" + "=" * 70)
    print("[7] 磁盘空间检查")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command("df -h /home/ubuntu/video-app", get_pty=True)
    df_output = stdout.read().decode('utf-8')
    print(df_output)

    # 8. 文件完整性检查
    print("\n" + "=" * 70)
    print("[8] 关键文件检查")
    print("=" * 70)

    critical_files = [
        f"{REMOTE_DIR}/app/api_sync.py",
        f"{REMOTE_DIR}/app/config.py",
        f"{REMOTE_DIR}/venv/bin/uvicorn",
        "/etc/systemd/system/video-api.service"
    ]

    for file_path in critical_files:
        stdin, stdout, stderr = ssh.exec_command(f"test -f {file_path} && echo 'EXISTS' || echo 'MISSING'", get_pty=True)
        result = stdout.read().decode('utf-8').strip()

        if result == "EXISTS":
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - 文件缺失!")

    # 9. 运行时长
    print("\n" + "=" * 70)
    print("[9] 服务运行时长")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command("ps -p $(pgrep -f 'uvicorn.*video-app' | head -1) -o etime= 2>/dev/null || echo '未运行'", get_pty=True)
    uptime_output = stdout.read().decode('utf-8').strip()

    if uptime_output and uptime_output != "未运行":
        print(f"✅ 服务已运行: {uptime_output}")
    else:
        print("⚠️  无法获取运行时长")

    # 10. 防火墙状态
    print("\n" + "=" * 70)
    print("[10] 防火墙状态")
    print("=" * 70)
    stdin, stdout, stderr = ssh.exec_command("sudo ufw status | grep -E '(80/tcp|Status)'", get_pty=True)
    ufw_output = stdout.read().decode('utf-8')
    print(ufw_output)

    # 最终总结
    print("\n" + "=" * 70)
    print("验证总结")
    print("=" * 70)

    all_checks_passed = (
        is_active == "active" and
        is_enabled == "enabled" and
        ps_output.strip() != "" and
        netstat_output.strip() != "" and
        success_count >= 4
    )

    if all_checks_passed:
        print("\n✅✅✅ 后端服务部署成功且持续运行中! ✅✅✅")
        print("\n服务状态:")
        print("  - systemd 服务: ✅ 运行中")
        print("  - 进程状态: ✅ 正常")
        print("  - 端口监听: ✅ 端口 80")
        print(f"  - API 健康: ✅ {success_count}/5 成功")
        print("  - 开机自启: ✅ 已启用")
        print("\n访问信息:")
        print(f"  - 健康检查: http://{SERVER}/health")
        print(f"  - API 文档: http://{SERVER}/docs")
        print(f"  - 上传接口: http://{SERVER}/api/upload")
        print("\n⚠️  注意: 如果从外网无法访问,请在云服务商控制台配置安全组,允许端口 80 的入站流量")
    else:
        print("\n⚠️  部署存在问题,请查看上方详细信息")

        if is_active != "active":
            print("  - ❌ systemd 服务未运行")
        if is_enabled != "enabled":
            print("  - ⚠️  开机自启未启用")
        if not ps_output.strip():
            print("  - ❌ 进程未运行")
        if not netstat_output.strip():
            print("  - ❌ 端口未监听")
        if success_count < 4:
            print(f"  - ⚠️  API 健康检查失败率高 ({5-success_count}/5)")

    print("\n" + "=" * 70)

except Exception as e:
    print(f"\n❌ 验证过程出错: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
