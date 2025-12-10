#!/usr/bin/env python3
"""
简化版处理测试 - 使用兼容的FFmpeg滤镜
"""

import os
import sys
import time
import subprocess
import json

print("=" * 80)
print("简化版视频处理测试")
print("=" * 80)

# 测试视频路径
INPUT_VIDEO = "temp_uploads/1_edited.mp4"
OUTPUT_VIDEO = "temp_uploads/output_simple.mp4"

if not os.path.exists(INPUT_VIDEO):
    print(f"\n❌ 错误: 测试视频不存在")
    sys.exit(1)

print(f"\n输入: {INPUT_VIDEO}")
print(f"输出: {OUTPUT_VIDEO}")

# 简化的滤镜链 - 只使用确保兼容的滤镜
video_filters = [
    # 时序调整
    "setpts=0.995*PTS",

    # 颜色调整
    "hue=h=2:s=1.02",
    "eq=brightness=0.01:contrast=1.01",

    # 几何变换
    "crop=1900:1076:2:2",
    "scale=1904:1080",

    # 添加噪声
    "noise=alls=2:allf=t",

    # 轻微模糊
    "boxblur=luma_radius=0.3:luma_power=1",
]

audio_filters = [
    # 音量微调
    "volume=1.001",

    # 时域拉伸
    "atempo=0.999",

    # EQ调整
    "equalizer=f=1000:width=100:g=0.2",
    "equalizer=f=3000:width=200:g=-0.1",

    # 回声效果
    "aecho=in_gain=0.9:out_gain=0.9:delays=10:decays=0.2",

    # 最终标准化
    "loudnorm=i=-16:lra=11:tp=-1.5",
]

# 构建FFmpeg命令
cmd = [
    "ffmpeg", "-y", "-i", INPUT_VIDEO,
    "-vf", ",".join(video_filters),
    "-af", ",".join(audio_filters),
    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "23",
    "-c:a", "aac",
    "-b:a", "192k",
    "-map_metadata", "-1",
    OUTPUT_VIDEO
]

print("\n处理中...")
print(f"视频滤镜数: {len(video_filters)}")
print(f"音频滤镜数: {len(audio_filters)}")

start_time = time.time()

try:
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True
    )

    processing_time = time.time() - start_time

    if os.path.exists(OUTPUT_VIDEO):
        output_size = os.path.getsize(OUTPUT_VIDEO) / (1024*1024)
        input_size = os.path.getsize(INPUT_VIDEO) / (1024*1024)

        print(f"\n✅ 处理成功!")
        print(f"  耗时: {processing_time:.2f} 秒")
        print(f"  输入大小: {input_size:.2f} MB")
        print(f"  输出大小: {output_size:.2f} MB")
        print(f"  大小变化: {((output_size - input_size) / input_size * 100):.1f}%")

        print(f"\n应用的技术:")
        print(f"  ✓ 时序特征混淆")
        print(f"  ✓ 色彩调整")
        print(f"  ✓ 几何变换")
        print(f"  ✓ 纹理噪声")
        print(f"  ✓ 音频EQ调整")
        print(f"  ✓ 音频回声")

        # 分析输出视频
        print(f"\n分析输出视频...")
        probe_cmd = [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", OUTPUT_VIDEO
        ]

        probe_result = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
        probe_data = json.loads(probe_result.stdout)

        for stream in probe_data.get("streams", []):
            if stream["codec_type"] == "video":
                print(f"  视频编码: {stream.get('codec_name')}")
                print(f"  分辨率: {stream.get('width')}x{stream.get('height')}")
                print(f"  帧率: {stream.get('r_frame_rate')}")
            elif stream["codec_type"] == "audio":
                print(f"  音频编码: {stream.get('codec_name')}")
                print(f"  采样率: {stream.get('sample_rate')} Hz")
                print(f"  声道: {stream.get('channels')}")

    else:
        print(f"\n❌ 输出文件未生成")

except subprocess.CalledProcessError as e:
    print(f"\n❌ 处理失败:")
    print(e.stderr.decode())
except Exception as e:
    print(f"\n❌ 发生错误: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("测试完成")
print("=" * 80)
