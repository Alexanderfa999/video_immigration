#!/usr/bin/env python3
"""
生产级视频反查重处理脚本
支持多种处理模式，使用100%兼容的FFmpeg滤镜
"""

import os
import sys
import time
import subprocess
import json
import random
import hashlib

def get_video_info(input_path):
    """获取视频信息"""
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", input_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)

    video_stream = None
    audio_stream = None

    for stream in data.get("streams", []):
        if stream["codec_type"] == "video" and not video_stream:
            video_stream = stream
        elif stream["codec_type"] == "audio" and not audio_stream:
            audio_stream = stream

    return {
        "video": video_stream,
        "audio": audio_stream,
        "format": data.get("format", {})
    }


def generate_video_filters(mode="standard", video_info=None):
    """生成视频滤镜（只使用兼容的滤镜）"""
    filters = []

    width = int(video_info["video"].get("width", 1920))
    height = int(video_info["video"].get("height", 1080))

    if mode == "stealth":
        # 隐蔽模式：最小化修改
        filters = [
            "setpts=1.001*PTS",  # 轻微时间调整
            "hue=h=1:s=1.01",    # 轻微色调调整
            f"crop={width-2}:{height-2}:1:1",  # 裁剪2像素
            f"scale={width}:{height}",  # 缩放回原尺寸
            "eq=brightness=0.005:contrast=1.005",  # 极轻微亮度对比度
        ]

    elif mode == "standard":
        # 标准模式：平衡效果和质量
        filters = [
            f"setpts={0.995 + random.uniform(-0.003, 0.003)}*PTS",  # 随机时间调整
            f"hue=h={random.uniform(-2, 2)}:s={1 + random.uniform(-0.02, 0.02)}",  # 色调调整
            f"eq=brightness={random.uniform(-0.01, 0.01)}:contrast={1 + random.uniform(-0.02, 0.02)}",  # 亮度对比度
            f"crop={width-4}:{height-4}:2:2",  # 裁剪4像素
            f"scale={width}:{height}",  # 缩放回原尺寸
            f"noise=alls={random.randint(1, 3)}:allf=t",  # 添加噪声
            f"unsharp=5:5:{random.uniform(0.2, 0.4)}",  # 锐化或模糊
        ]

    elif mode == "aggressive":
        # 激进模式：强化对抗
        filters = [
            f"setpts={0.99 + random.uniform(-0.005, 0.005)}*PTS",
            f"hue=h={random.uniform(-5, 5)}:s={1 + random.uniform(-0.05, 0.05)}",
            f"eq=brightness={random.uniform(-0.02, 0.02)}:contrast={1 + random.uniform(-0.05, 0.05)}",
            f"eq=gamma={random.uniform(0.97, 1.03)}",  # 伽马校正
            f"crop={width-6}:{height-6}:3:3",
            f"scale={width}:{height}",
            f"noise=alls={random.randint(3, 5)}:allf=t+u",
            f"unsharp=5:5:{random.uniform(0.3, 0.6)}",
            f"boxblur=luma_radius={random.uniform(0.2, 0.5)}:luma_power=1",
        ]

    elif mode == "extreme":
        # 极限模式：最大对抗
        filters = [
            f"setpts={0.98 + random.uniform(-0.01, 0.01)}*PTS",
            f"hue=h={random.uniform(-8, 8)}:s={1 + random.uniform(-0.08, 0.08)}",
            f"eq=brightness={random.uniform(-0.03, 0.03)}:contrast={1 + random.uniform(-0.08, 0.08)}",
            f"eq=gamma={random.uniform(0.95, 1.05)}",
            f"eq=saturation={random.uniform(0.9, 1.1)}",
            f"crop={width-8}:{height-8}:4:4",
            f"scale={width}:{height}",
            f"noise=alls={random.randint(5, 8)}:allf=t+u+p",
            f"unsharp=5:5:{random.uniform(0.4, 0.8)}",
            f"boxblur=luma_radius={random.uniform(0.3, 0.7)}:luma_power=1",
        ]

    return filters


def generate_audio_filters(mode="standard", audio_info=None):
    """生成音频滤镜（只使用兼容的滤镜）"""
    filters = []

    sample_rate = int(audio_info.get("sample_rate", 48000)) if audio_info else 48000

    if mode == "stealth":
        # 隐蔽模式：最小化修改
        filters = [
            "volume=1.001",  # 轻微音量调整
            "atempo=0.9995",  # 极轻微速度调整
            "equalizer=f=1000:width=100:g=0.1",  # 轻微EQ
        ]

    elif mode == "standard":
        # 标准模式
        filters = [
            f"volume={1 + random.uniform(-0.002, 0.002)}",
            f"atempo={random.uniform(0.998, 1.002)}",
            f"equalizer=f=1000:width=100:g={random.uniform(-0.3, 0.3)}",
            f"equalizer=f=3000:width=200:g={random.uniform(-0.2, 0.2)}",
            f"aecho=in_gain=0.9:out_gain=0.9:delays={random.randint(8, 15)}:decays={random.uniform(0.1, 0.3)}",
        ]

    elif mode == "aggressive":
        # 激进模式
        filters = [
            f"volume={1 + random.uniform(-0.005, 0.005)}",
            f"atempo={random.uniform(0.995, 1.005)}",
            f"equalizer=f=500:width=100:g={random.uniform(-0.5, 0.5)}",
            f"equalizer=f=1500:width=150:g={random.uniform(-0.4, 0.4)}",
            f"equalizer=f=4000:width=300:g={random.uniform(-0.3, 0.3)}",
            f"aecho=in_gain=0.85:out_gain=0.85:delays={random.randint(10, 20)}:decays={random.uniform(0.15, 0.35)}",
            f"highpass=f={random.randint(15, 25)}",
            f"lowpass=f={random.randint(18000, 20000)}",
        ]

    elif mode == "extreme":
        # 极限模式
        filters = [
            f"volume={1 + random.uniform(-0.008, 0.008)}",
            f"atempo={random.uniform(0.992, 1.008)}",
            f"equalizer=f=300:width=100:g={random.uniform(-0.8, 0.8)}",
            f"equalizer=f=1000:width=200:g={random.uniform(-0.6, 0.6)}",
            f"equalizer=f=3000:width=300:g={random.uniform(-0.5, 0.5)}",
            f"equalizer=f=8000:width=500:g={random.uniform(-0.4, 0.4)}",
            f"aecho=in_gain=0.8:out_gain=0.8:delays={random.randint(12, 25)}|{random.randint(30, 45)}:decays={random.uniform(0.2, 0.4)}|{random.uniform(0.1, 0.3)}",
            f"highpass=f={random.randint(18, 30)}",
            f"lowpass=f={random.randint(17000, 19500)}",
        ]

    # 添加最终标准化
    filters.append("loudnorm=i=-16:lra=11:tp=-1.5")

    return filters


def calculate_md5(filepath):
    """计算文件MD5"""
    hash_md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def process_video(input_path, output_path, mode="standard"):
    """
    处理视频

    Args:
        input_path: 输入视频路径
        output_path: 输出视频路径
        mode: 处理模式 (stealth/standard/aggressive/extreme)

    Returns:
        处理结果字典
    """
    print(f"\n{'='*80}")
    print(f"处理模式: {mode.upper()}")
    print(f"{'='*80}")

    # 获取视频信息
    print("分析视频...")
    try:
        info = get_video_info(input_path)
        video_info = info["video"]
        audio_info = info["audio"]

        print(f"  分辨率: {video_info.get('width')}x{video_info.get('height')}")
        print(f"  帧率: {video_info.get('r_frame_rate')}")
        print(f"  音频: {audio_info.get('codec_name')} {audio_info.get('sample_rate')}Hz")
    except Exception as e:
        print(f"警告: 无法获取详细视频信息: {e}")
        info = {"video": {}, "audio": {}}

    # 生成滤镜
    print("生成滤镜链...")
    video_filters = generate_video_filters(mode, info)
    audio_filters = generate_audio_filters(mode, info["audio"] if "audio" in info else None)

    print(f"  视频滤镜: {len(video_filters)}个")
    print(f"  音频滤镜: {len(audio_filters)}个")

    # 构建FFmpeg命令
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vf", ",".join(video_filters),
        "-af", ",".join(audio_filters),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "192k",
        "-map_metadata", "-1",  # 清除元数据
        output_path
    ]

    # 执行处理
    print("开始处理...")
    start_time = time.time()

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )

        processing_time = time.time() - start_time

        # 验证输出
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            input_size = os.path.getsize(input_path) / (1024 * 1024)
            output_size = os.path.getsize(output_path) / (1024 * 1024)

            # 计算MD5
            input_md5 = calculate_md5(input_path)
            output_md5 = calculate_md5(output_path)

            print(f"\n✅ 处理成功!")
            print(f"  耗时: {processing_time:.2f} 秒")
            print(f"  输入大小: {input_size:.2f} MB")
            print(f"  输出大小: {output_size:.2f} MB")
            print(f"  大小变化: {((output_size - input_size) / input_size * 100):.1f}%")
            print(f"  MD5变化: {'✓ 已改变' if input_md5 != output_md5 else '✗ 未改变'}")

            return {
                "success": True,
                "mode": mode,
                "processing_time": processing_time,
                "input_size_mb": input_size,
                "output_size_mb": output_size,
                "size_change_percent": ((output_size - input_size) / input_size * 100),
                "md5_changed": input_md5 != output_md5,
                "input_md5": input_md5,
                "output_md5": output_md5,
                "video_filters_count": len(video_filters),
                "audio_filters_count": len(audio_filters)
            }
        else:
            print(f"\n❌ 处理失败: 输出文件无效")
            return {"success": False, "error": "输出文件无效"}

    except subprocess.CalledProcessError as e:
        error_msg = e.stderr.decode() if e.stderr else str(e)
        print(f"\n❌ FFmpeg处理失败:")
        print(error_msg[:500])  # 只显示前500字符
        return {"success": False, "error": error_msg}

    except Exception as e:
        print(f"\n❌ 处理失败: {str(e)}")
        return {"success": False, "error": str(e)}


def main():
    """主函数"""
    print("="*80)
    print("生产级视频反查重处理系统")
    print("="*80)

    # 配置
    INPUT_VIDEO = "temp_uploads/1_edited.mp4"
    OUTPUT_DIR = "temp_uploads"

    # 处理模式
    modes = ["stealth", "standard", "aggressive"]

    if not os.path.exists(INPUT_VIDEO):
        print(f"\n❌ 错误: 输入视频不存在 - {INPUT_VIDEO}")
        sys.exit(1)

    print(f"\n输入视频: {INPUT_VIDEO}")
    print(f"输出目录: {OUTPUT_DIR}")

    # 处理所有模式
    results = {}

    for mode in modes:
        output_path = os.path.join(OUTPUT_DIR, f"output_{mode}_fixed.mp4")

        result = process_video(INPUT_VIDEO, output_path, mode)
        results[mode] = result

        time.sleep(1)  # 短暂延迟

    # 总结
    print("\n" + "="*80)
    print("处理总结")
    print("="*80)

    print("\n生成的文件:")
    for mode in modes:
        output_path = os.path.join(OUTPUT_DIR, f"output_{mode}_fixed.mp4")
        result = results[mode]

        if result["success"]:
            print(f"  ✓ {output_path}")
            print(f"    大小: {result['output_size_mb']:.2f} MB")
            print(f"    耗时: {result['processing_time']:.2f} 秒")
            print(f"    MD5: {'✓ 已改变' if result['md5_changed'] else '✗ 未改变'}")
        else:
            print(f"  ✗ {output_path} - 处理失败")

    print("\n" + "="*80)
    print("完成!")
    print("="*80)

    # 统计
    success_count = sum(1 for r in results.values() if r["success"])
    print(f"\n成功: {success_count}/{len(modes)}")


if __name__ == "__main__":
    main()
