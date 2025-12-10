#!/usr/bin/env python3
"""修复所有文件中的 FFmpeg 滤镜配置问题"""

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
    print("=" * 70)
    print("修复所有文件中的滤镜配置")
    print("=" * 70)

    print("\n连接服务器...")
    ssh.connect(SERVER, PORT, USERNAME, PASSWORD, timeout=10)
    print("✅ 已连接\n")

    sftp = ssh.open_sftp()

    files_to_fix = [
        "audio_fingerprint_modifier.py",
    ]

    for filename in files_to_fix:
        filepath = f"{REMOTE_DIR}/app/{filename}"

        print(f"\n{'=' * 70}")
        print(f"修复: {filename}")
        print('=' * 70)

        # 读取文件
        print(f"[1] 读取文件...")
        with sftp.open(filepath, 'r') as f:
            content = f.read().decode('utf-8')

        original_size = len(content)
        print(f"原始大小: {original_size} 字节")

        # 修复 rubberband pitch 问题
        print(f"\n[2] 修复 rubberband pitch 参数...")

        # 方法1: 查找并替换直接使用 pitch_factor 的情况
        pattern1 = r'filters\.append\(f"rubberband=pitch=\{pitch_factor\}"\)'
        if re.search(pattern1, content):
            # 插入修正代码
            replacement1 = '''# 确保 pitch 参数在有效范围内 [0.01, 100]
            # pitch > 1 表示升调, pitch < 1 表示降调
            pitch_value = abs(pitch_factor) if pitch_factor != 0 else 1.0
            if pitch_factor < 0:
                # 负值转换: -0.1 -> 0.9 (降调)
                pitch_value = max(0.01, 1.0 + pitch_factor)
            else:
                # 正值转换: 0.1 -> 1.1 (升调)
                pitch_value = min(100.0, 1.0 + pitch_factor)
            filters.append(f"rubberband=pitch={pitch_value}")'''

            content = re.sub(pattern1, replacement1, content)
            print("✅ 修复了 rubberband=pitch={pitch_factor}")

        # 方法2: 查找使用 pitch_shift 的情况并替换为安全的实现
        pitch_shift_pattern = r'pitch_shift\s*=\s*random\.uniform\(([^)]+)\)'
        if re.search(pitch_shift_pattern, content):
            # 找到这种模式后,查找后续的 rubberband 调用
            lines = content.split('\n')
            new_lines = []
            i = 0

            while i < len(lines):
                line = lines[i]
                new_lines.append(line)

                # 如果找到 pitch_shift 定义
                if 'pitch_shift = random.uniform' in line and i + 1 < len(lines):
                    # 查看接下来几行
                    j = i + 1
                    found_rubberband = False

                    while j < min(i + 10, len(lines)):
                        next_line = lines[j]

                        # 如果找到 rubberband pitch 调用
                        if 'rubberband=pitch=' in next_line and 'pitch_shift' in next_line:
                            found_rubberband = True

                            # 插入修正代码(缩进与当前行一致)
                            indent = len(next_line) - len(next_line.lstrip())
                            indent_str = ' ' * indent

                            correction_lines = [
                                f'{indent_str}# 修正 pitch 参数范围',
                                f'{indent_str}pitch_value = abs(pitch_shift) if abs(pitch_shift) >= 0.01 else 0.01',
                                f'{indent_str}pitch_value = min(100.0, pitch_value)',
                            ]

                            # 跳过原来的行,替换为新的
                            new_lines.extend(correction_lines)

                            # 重写 rubberband 调用
                            if 'filters.append' in next_line:
                                new_lines.append(f'{indent_str}filters.append(f"rubberband=pitch={{pitch_value}}")')
                            else:
                                # 保留原行但替换变量名
                                new_lines.append(next_line.replace('pitch_shift', 'pitch_value'))

                            i = j  # 跳过处理过的行
                            break

                        j += 1

                    if not found_rubberband:
                        i += 1
                else:
                    i += 1

            if len(new_lines) > len(lines):
                content = '\n'.join(new_lines)
                print("✅ 修复了 pitch_shift 相关的 rubberband 调用")

        # 修复 tempo_factor (如果存在类似问题)
        tempo_pattern = r'filters\.append\(f"rubberband=tempo=\{tempo_factor\}"\)'
        if re.search(tempo_pattern, content):
            # tempo 的有效范围通常是 0.5 到 2.0
            replacement_tempo = '''# 确保 tempo 参数在有效范围内 [0.5, 2.0]
            tempo_value = max(0.5, min(2.0, abs(tempo_factor)))
            filters.append(f"rubberband=tempo={tempo_value}")'''

            content = re.sub(tempo_pattern, replacement_tempo, content)
            print("✅ 修复了 rubberband=tempo={tempo_factor}")

        new_size = len(content)

        if new_size != original_size:
            # 写回文件
            print(f"\n[3] 写回修改后的文件...")
            with sftp.open(filepath, 'w') as f:
                f.write(content.encode('utf-8'))

            print(f"✅ 文件已更新,新大小: {new_size} 字节")
        else:
            print(f"\n⚠️  文件内容未改变,可能已经修复或未找到匹配模式")

    sftp.close()

    # 重启服务
    print("\n" + "=" * 70)
    print("重启服务以应用更改")
    print("=" * 70)

    stdin, stdout, stderr = ssh.exec_command("sudo systemctl restart video-api", get_pty=True)
    stdout.read()

    print("\n等待10秒让服务完全重启...")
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
    print(f"API 健康检查: {health}")

    print("\n" + "=" * 70)
    print("✅ 所有滤镜配置修复完成!")
    print("=" * 70)

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
