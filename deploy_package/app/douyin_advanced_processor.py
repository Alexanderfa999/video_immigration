"""
抖音专用高级反检测处理器 - Douyin Advanced Anti-Detection Processor

专门针对抖音平台的视频查重系统设计的对抗算法
使用100%兼容的FFmpeg滤镜，确保稳定运行
"""

import random
import math
import subprocess
import json
from typing import List, Dict, Tuple
import numpy as np


class DouyinAdvancedProcessor:
    """抖音高级反检测处理器"""

    def __init__(self):
        """初始化处理器"""
        random.seed()
        np.random.seed()

    def analyze_video(self, input_path: str) -> Dict:
        """分析视频特征"""
        cmd = [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", input_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        probe_data = json.loads(result.stdout)

        video_stream = None
        audio_stream = None

        for stream in probe_data["streams"]:
            if stream["codec_type"] == "video" and video_stream is None:
                video_stream = stream
            elif stream["codec_type"] == "audio" and audio_stream is None:
                audio_stream = stream

        return {
            "video": video_stream,
            "audio": audio_stream,
            "format": probe_data["format"]
        }

    def generate_video_filters(self, features: Dict, intensity: str) -> List[str]:
        """生成视频滤镜链 - 只使用经过验证的滤镜"""
        filters = []

        width = int(features["video"].get("width", 1920))
        height = int(features["video"].get("height", 1080))
        fps = float(features["video"].get("r_frame_rate", "25/1").split("/")[0])

        # 1. 时序变换 - 使用简单但有效的PTS调整
        speed_factor = random.uniform(0.98, 1.02)
        filters.append(f"setpts={speed_factor}*PTS")

        # 2. 色彩空间转换链 - 使用 colormatrix 进行色彩转换
        if intensity in ["moderate", "aggressive"]:
            filters.append("colormatrix=bt709:bt601")
            filters.append("colormatrix=bt601:bt709")

        # 3. 色调调整 - 微妙的色彩偏移
        hue_shift = random.uniform(-3, 3)
        saturation = 1 + random.uniform(-0.02, 0.02)
        filters.append(f"hue=h={hue_shift}:s={saturation}")

        # 4. 亮度对比度调整
        brightness = random.uniform(-0.01, 0.01)
        contrast = 1 + random.uniform(-0.02, 0.02)
        filters.append(f"eq=brightness={brightness}:contrast={contrast}")

        # 5. 伽马校正 - 非线性亮度变换
        if intensity in ["moderate", "aggressive"]:
            gamma = random.uniform(0.97, 1.03)
            filters.append(f"eq=gamma={gamma}")

        # 6. 锐化/模糊 - 纹理特征修改
        if random.random() > 0.5:
            unsharp_amount = random.uniform(0.1, 0.3)
            filters.append(f"unsharp=luma_msize_x=3:luma_msize_y=3:luma_amount={unsharp_amount}")
        else:
            blur_radius = random.uniform(0.2, 0.4)
            filters.append(f"boxblur=luma_radius={blur_radius}:luma_power=1")

        # 7. 几何变换 - 微小的裁剪和缩放
        crop_pixels = random.randint(1, 4)
        new_width = width - 2 * crop_pixels
        new_height = height - 2 * crop_pixels
        filters.append(f"crop={new_width}:{new_height}:{crop_pixels}:{crop_pixels}")
        filters.append(f"scale={width}:{height}")

        # 8. 噪声注入 - 破坏像素级特征
        noise_strength = random.randint(1, 3)
        filters.append(f"noise=alls={noise_strength}:allf=t+u")

        # 9. 帧率微调
        if intensity == "aggressive":
            fps_adjusted = fps * random.uniform(0.99, 1.01)
            filters.append(f"fps={fps_adjusted:.2f}")

        return filters

    def generate_audio_filters(self, features: Dict, intensity: str) -> List[str]:
        """生成音频滤镜链 - 只使用兼容的音频滤镜"""
        filters = []

        if not features.get("audio"):
            return filters

        sample_rate = int(features["audio"]["sample_rate"])

        # 1. 音量微调
        volume_factor = random.uniform(0.98, 1.02)
        filters.append(f"volume={volume_factor}")

        # 2. 高通/低通滤波 - 频谱特征修改
        if random.random() > 0.5:
            highpass_freq = random.randint(15, 25)
            filters.append(f"highpass=f={highpass_freq}")
        else:
            lowpass_freq = random.randint(18000, 20000)
            filters.append(f"lowpass=f={lowpass_freq}")

        # 3. 均衡器 - 特定频段调整
        if intensity in ["moderate", "aggressive"]:
            eq_freq = random.randint(800, 1200)
            eq_gain = random.uniform(-0.5, 0.5)
            filters.append(f"equalizer=f={eq_freq}:width=100:g={eq_gain}")

        # 4. 相位器 - 轻微相位失真
        if intensity == "aggressive":
            filters.append("aphaser=in_gain=0.4:out_gain=0.74:delay=3:decay=0.4:speed=0.5")

        # 5. 回声效果 - 时域特征混淆
        delay = random.randint(10, 30)
        decay = random.uniform(0.3, 0.5)
        filters.append(f"aecho=in_gain=0.8:out_gain=0.9:delays={delay}:decays={decay}")

        # 6. 采样率微调
        if intensity in ["moderate", "aggressive"]:
            rate_shift = random.uniform(-0.001, 0.001)
            new_rate = int(sample_rate * (1 + rate_shift))
            filters.append(f"asetrate={new_rate}")
            filters.append(f"aresample={sample_rate}")

        return filters

    def process(self, input_path: str, output_path: str, intensity: str = "moderate") -> bool:
        """
        执行完整的反检测处理

        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            intensity: 处理强度 (subtle/moderate/aggressive)

        Returns:
            处理是否成功
        """
        try:
            # 分析视频
            features = self.analyze_video(input_path)

            # 生成滤镜
            video_filters = self.generate_video_filters(features, intensity)
            audio_filters = self.generate_audio_filters(features, intensity)

            # 构建FFmpeg命令
            cmd = ["ffmpeg", "-y", "-i", input_path]

            # 添加视频滤镜
            if video_filters:
                cmd.extend(["-vf", ",".join(video_filters)])

            # 添加音频滤镜
            if audio_filters:
                cmd.extend(["-af", ",".join(audio_filters)])

            # 编码参数 - 随机化以破坏编码指纹
            crf = random.randint(18, 23)
            keyint = random.randint(24, 48)
            min_keyint = random.randint(12, 24)
            audio_bitrate = random.randint(128, 192)

            cmd.extend([
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", str(crf),
                "-g", str(keyint),
                "-keyint_min", str(min_keyint),
                "-sc_threshold", "0",
                "-c:a", "aac",
                "-b:a", f"{audio_bitrate}k",
                "-ar", "48000",
                "-map_metadata", "-1",
                "-movflags", "+faststart",
                output_path
            ])

            # 执行处理
            print(f"执行FFmpeg命令: {' '.join(cmd[:10])}...")
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )

            print(f"处理成功: {output_path}")
            return True

        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            print(f"FFmpeg处理失败:\n{error_msg}")
            return False
        except Exception as e:
            print(f"处理失败: {str(e)}")
            return False


def test_processor():
    """测试处理器"""
    processor = DouyinAdvancedProcessor()

    input_file = "temp_uploads/1_edited.mp4"
    output_file = "temp_uploads/douyin_processed.mp4"

    print("开始测试抖音反检测处理器...")
    success = processor.process(input_file, output_file, intensity="moderate")

    if success:
        print("✓ 处理成功!")
    else:
        print("✗ 处理失败")

    return success


if __name__ == "__main__":
    test_processor()
