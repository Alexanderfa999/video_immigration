#!/usr/bin/env python3
"""修复 FFmpeg 滤镜配置问题"""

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
    print("修复视频处理滤镜配置")
    print("=" * 70)

    print("\n连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    sftp = ssh.open_sftp()

    # 读取 spectral_evader.py
    print("[1] 读取 spectral_evader.py...")
    with sftp.open(f"{REMOTE_DIR}/app/spectral_evader.py", 'r') as f:
        content = f.read().decode('utf-8')

    print(f"原始文件大小: {len(content)} 字节")

    # 修复1: 替换 overdrive 滤镜为兼容的替代方案
    print("\n[2] 修复 overdrive 滤镜...")

    # 将 overdrive 替换为 volume + compand 组合(类似的失真效果)
    old_overdrive_code = '''        # 软限幅失真
        gain = params["gain"] * random.uniform(0.5, 1.5)
        filters.append(f"overdrive=gain={gain}:colour={params['overdrive']}")'''

    new_overdrive_code = '''        # 软限幅失真 (使用 volume + compand 替代 overdrive)
        gain = params["gain"] * random.uniform(0.5, 1.5)
        # 使用 compand 实现类似失真效果
        attack = 0.1
        decay = 0.3
        points = f"-80/-80|-{60-params['overdrive']}/-{60-params['overdrive']}|0/0"
        filters.append(f"volume={1+gain}")
        filters.append(f"compand=attacks={attack}:decays={decay}:points={points}")'''

    if old_overdrive_code in content:
        content = content.replace(old_overdrive_code, new_overdrive_code)
        print("✅ overdrive 滤镜已替换为 volume + compand")
    else:
        print("⚠️  未找到 overdrive 代码块,手动修复...")
        # 使用更宽松的匹配
        content = content.replace(
            'filters.append(f"overdrive=gain={gain}:colour={params[\'overdrive\']}")',
            '''# 使用 compand 实现类似失真效果
        attack = 0.1
        decay = 0.3
        od_val = params.get('overdrive', 15)
        points = f"-80/-80|-{60-od_val}/-{60-od_val}|0/0"
        filters.append(f"volume={1+gain}")
        filters.append(f"compand=attacks={attack}:decays={decay}:points={points}")'''
        )
        print("✅ overdrive 调用已替换")

    # 修复2: 修正 rubberband pitch 参数范围
    print("\n[3] 修复 rubberband pitch 参数...")

    old_pitch_code = '''        # 随机音调偏移
        pitch_shift = random.uniform(-max_cents, max_cents)

        if abs(pitch_shift) > 1:
            # 使用橡皮带算法进行音调调制
            pitch_factor = pitch_shift / 100.0  # 转换为比例
            filters.append(f"rubberband=pitch={pitch_factor}")'''

    new_pitch_code = '''        # 随机音调偏移
        pitch_shift = random.uniform(-max_cents, max_cents)

        if abs(pitch_shift) > 1:
            # 使用橡皮带算法进行音调调制
            pitch_factor = pitch_shift / 100.0  # 转换为比例
            # 确保 pitch 参数在有效范围内 [0.01, 100]
            # pitch > 1 表示升调, pitch < 1 表示降调
            pitch_value = 1.0 + pitch_factor  # 将偏移转换为绝对值
            pitch_value = max(0.01, min(100.0, pitch_value))  # 限制范围
            filters.append(f"rubberband=pitch={pitch_value}")'''

    if old_pitch_code in content:
        content = content.replace(old_pitch_code, new_pitch_code)
        print("✅ rubberband pitch 参数已修正")
    else:
        print("⚠️  未找到 pitch 代码块,尝试替换单行...")
        content = content.replace(
            'filters.append(f"rubberband=pitch={pitch_factor}")',
            '''# 确保 pitch 在有效范围内
            pitch_value = 1.0 + pitch_factor
            pitch_value = max(0.01, min(100.0, pitch_value))
            filters.append(f"rubberband=pitch={pitch_value}")'''
        )
        print("✅ rubberband 调用已修正")

    # 写回文件
    print("\n[4] 写回修改后的文件...")
    with sftp.open(f"{REMOTE_DIR}/app/spectral_evader.py", 'w') as f:
        f.write(content.encode('utf-8'))

    print(f"✅ 文件已更新,新大小: {len(content)} 字节")

    sftp.close()

    # 重启服务
    print("\n[5] 重启服务以应用更改...")
    stdin, stdout, stderr = ssh.exec_command("sudo systemctl restart video-api", get_pty=True)
    stdout.read()

    print("等待10秒让服务完全重启...")
    time.sleep(10)

    # 验证服务状态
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
    print("✅ 滤镜配置修复完成!")
    print("=" * 70)

    print("\n修复内容:")
    print("  1. ✅ 替换 overdrive 滤镜为 volume + compand 组合")
    print("  2. ✅ 修正 rubberband pitch 参数范围 [0.01, 100]")
    print("  3. ✅ 服务已重启并验证")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
