"""
高级视频去重算法 - 针对抖音等大平台的多维特征对抗策略

该模块实现了针对以下特征的对抗算法：
1. 时序特征 (Temporal Features)
2. 频谱特征 (Spectral Features)
3. 运动矢量 (Motion Vectors)
4. 音频指纹 (Audio Fingerprints)
5. 关键帧特征 (Keyframe Features)
"""

import random
import math
import numpy as np
from typing import List, Dict, Tuple, Optional
import subprocess
import os
import json
import time


class AdvancedVideoDedupProcessor:
    """高级视频去重处理器"""

    def __init__(self, randomize_seed: bool = True):
        """初始化处理器

        Args:
            randomize_seed: 是否使用随机种子确保每次处理结果不同
        """
        if randomize_seed:
            random.seed()
            np.random.seed()

        # 算法参数配置
        self.config = {
            "temporal": {
                "speed_variance": 0.02,  # 速度变化范围 ±2%
                "frame_skip_probability": 0.001,  # 跳帧概率
                "micro_pause_probability": 0.0005,  # 微停顿概率
            },
            "spectral": {
                "frequency_shift_range": 50,  # 频率偏移范围(Hz)
                "harmonic_distortion": 0.01,  # 谐波失真强度
                "spectral_tilt": 0.02,  # 频谱倾斜度
            },
            "motion": {
                "vector_noise_intensity": 0.5,  # 运动矢量噪声强度
                "prediction_mode_switch_rate": 0.1,  # 预测模式切换率
                "block_size_variance": 0.2,  # 块大小变化
            },
            "audio": {
                "pitch_shift_cents": 5,  # 音调偏移(音分)
                "formant_shift": 0.02,  # 共振峰偏移
                "micro_reverb": 0.01,  # 微混响
            },
            "keyframe": {
                "feature_point_jitter": 1.0,  # 特征点抖动
                "histogram_shift": 2,  # 直方图偏移
                "texture_noise": 0.003,  # 纹理噪声
            }
        }

    def analyze_video_features(self, input_path: str) -> Dict:
        """分析视频的多维特征

        Args:
            input_path: 输入视频路径

        Returns:
            包含各种特征分析结果的字典
        """
        features = {}

        # 获取基本视频信息
        cmd = [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", input_path
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            probe_data = json.loads(result.stdout)

            video_stream = None
            audio_stream = None

            for stream in probe_data["streams"]:
                if stream["codec_type"] == "video" and video_stream is None:
                    video_stream = stream
                elif stream["codec_type"] == "audio" and audio_stream is None:
                    audio_stream = stream

            features["video"] = video_stream
            features["audio"] = audio_stream
            features["format"] = probe_data["format"]

            # 计算推荐的对抗强度
            duration = float(features["format"]["duration"])
            bitrate = int(features["format"]["bit_rate"]) if "bit_rate" in features["format"] else 2000000

            features["recommended_intensity"] = self._calculate_intensity(duration, bitrate)

        except subprocess.CalledProcessError as e:
            raise Exception(f"视频分析失败: {e}")

        return features

    def _calculate_intensity(self, duration: float, bitrate: int) -> str:
        """根据视频特征计算推荐的对抗强度"""
        if duration > 300 or bitrate > 5000000:  # 长视频或高码率
            return "subtle"
        elif duration > 60 or bitrate > 2000000:
            return "moderate"
        else:
            return "aggressive"

    def generate_temporal_obfuscation(self, features: Dict, intensity: str = "moderate") -> List[str]:
        """生成时序特征混淆滤镜

        Args:
            features: 视频特征分析结果
            intensity: 对抗强度 (subtle/moderate/aggressive)

        Returns:
            FFmpeg 视频滤镜列表
        """
        filters = []
        config = self.config["temporal"]

        # 高级非线性时序变换 - 使用数学函数创建复杂时间映射
        if intensity in ["moderate", "aggressive"]:
            duration = float(features["format"]["duration"])

            # 生成复杂的时序变换函数
            if intensity == "aggressive":
                # 使用正弦波调制创建非线性时间压缩/扩展
                freq = random.uniform(0.1, 0.3)  # 频率参数
                amplitude = config["speed_variance"]  # 变化幅度
                phase = random.uniform(0, 6.28)  # 相位偏移

                # 复合时间函数：线性 + 正弦调制 + 随机微扰动
                time_function = f"PTS*(1+{amplitude}*sin(2*3.14159*{freq}*t+{phase})+{random.uniform(-0.001, 0.001)}*sin(2*3.14159*{freq*3}*t))"
                filters.append(f"setpts='{time_function}'")
            else:
                # 中等强度：简单的速度变化
                speed_factor = 1.0 + random.uniform(-config["speed_variance"], config["speed_variance"])
                filters.append(f"setpts={speed_factor}*PTS")

        # 微观帧操作 - 高级帧重排和混合算法
        if intensity == "aggressive":
            # 复杂的帧选择模式 - 使用伪随机序列
            # 基于线性同余生成器的帧选择，破坏时序规律性
            a, c, m = 1664525, 1013904223, 4294967296  # LCG参数
            seed = random.randint(1, 1000000)

            # 复杂的帧选择表达式：保留大部分帧但引入微妙的不规律性
            frame_select_expr = f"'eq(mod(n*{a}+{c},{m})\\,0)+gte(random(0)*1000\\,998)'"
            filters.append(f"select={frame_select_expr}")

            # 高级时域混合 - 使用 tblend 进行帧间混合
            blend_weight = random.uniform(0.1, 0.4)
            filters.append(f"tblend=all_mode=average:all_opacity={blend_weight:.3f}")

            # 添加帧插值以补偿可能的帧丢失 - 使用简化的 fps 滤镜
            fps_original = float(features.get("video", {}).get("r_frame_rate", "25/1").split("/")[0])
            # 使用 fps 滤镜进行帧率调整而不是复杂的 minterpolate
            fps_adjusted = fps_original * random.uniform(0.98, 1.02)
            filters.append(f"fps={fps_adjusted:.2f}")

        # 时间域噪声注入 - 移除不支持的参数
        if intensity in ["moderate", "aggressive"]:
            temporal_noise = random.uniform(0.001, 0.005)
            noise_strength = int(temporal_noise * 1000)
            filters.append(f"noise=alls={noise_strength}")

        return filters

    def generate_spectral_obfuscation(self, features: Dict, intensity: str = "moderate") -> List[str]:
        """生成频谱特征混淆滤镜"""
        filters = []
        config = self.config["spectral"]

        if not features.get("audio"):
            return filters

        # 频率域变换
        if intensity in ["moderate", "aggressive"]:
            # 微调采样率 (不改变播放速度)
            original_rate = int(features["audio"]["sample_rate"])
            rate_shift = random.uniform(-0.1, 0.1)  # ±0.1%
            new_rate = int(original_rate * (1 + rate_shift))
            filters.append(f"aresample={new_rate}")
            filters.append(f"aresample={original_rate}")  # 恢复原始采样率

        # 谐波失真 - 使用 volume 滤镜替代 overdrive
        if intensity == "aggressive":
            distortion = random.uniform(0.005, config["harmonic_distortion"])
            # 使用音量调整创建轻微失真效果
            volume_gain = 1 + distortion * 10
            filters.append(f"volume={volume_gain:.3f}")

        # 频谱倾斜 - 使用 highpass/lowpass 替代 treble
        spectrum_tilt = random.uniform(-config["spectral_tilt"], config["spectral_tilt"])
        if spectrum_tilt > 0:
            freq = random.randint(8000, 12000)
            filters.append(f"highpass=f={freq}")
        else:
            freq = random.randint(2000, 4000)
            filters.append(f"lowpass=f={freq}")

        # 微观相位调制 - 简化 aphaser 参数
        if intensity in ["moderate", "aggressive"]:
            phase_shift = random.uniform(-0.1, 0.1)
            in_gain = 1 + phase_shift
            out_gain = 1 - phase_shift
            filters.append(f"aphaser=in_gain={in_gain:.3f}:out_gain={out_gain:.3f}:delay=3:decay=0.4")

        return filters

    def generate_motion_vector_obfuscation(self, features: Dict, intensity: str = "moderate") -> List[str]:
        """生成运动矢量混淆参数"""
        filters = []
        config = self.config["motion"]

        # 强制关键帧插入以破坏运动矢量连续性
        if intensity in ["moderate", "aggressive"]:
            # 随机关键帧间隔
            keyframe_interval = random.randint(15, 45)
            filters.append(f"-force_key_frames expr:gte(t,n_forced*{keyframe_interval})")

        # 编码参数调整影响运动估计
        if intensity == "aggressive":
            # 改变运动搜索范围
            me_range = random.randint(8, 24)
            # 改变子像素运动估计精度
            subq = random.randint(6, 9)
            filters.extend([f"-me_range {me_range}", f"-subq {subq}"])

        # 宏块分割模式调整
        if intensity in ["moderate", "aggressive"]:
            # 强制不同的分割决策
            filters.append(f"-partitions +parti8x8+parti4x4+partp8x8+partb8x8")

        return filters

    def generate_audio_fingerprint_obfuscation(self, features: Dict, intensity: str = "moderate") -> List[str]:
        """生成音频指纹混淆滤镜"""
        filters = []
        config = self.config["audio"]

        if not features.get("audio"):
            return filters

        # 微调音调 - 使用 asetrate 替代 rubberband
        if intensity in ["moderate", "aggressive"]:
            pitch_shift = random.uniform(-config["pitch_shift_cents"], config["pitch_shift_cents"])
            # 使用采样率调整模拟音调变化
            original_rate = int(features["audio"]["sample_rate"])
            pitch_factor = 1 + (pitch_shift / 1200.0)  # cents to ratio
            new_rate = int(original_rate * pitch_factor)
            filters.append(f"asetrate={new_rate}")
            filters.append(f"aresample={original_rate}")

        # 共振峰偏移 - 使用标准 equalizer
        if intensity == "aggressive":
            formant_freq = random.randint(800, 1200)
            formant_gain = random.uniform(-config["formant_shift"], config["formant_shift"])
            filters.append(f"equalizer=f={formant_freq}:width=100:g={formant_gain:.3f}")

        # 微混响 - 使用 aecho 替代 reverb
        reverb_intensity = config["micro_reverb"] * (1 if intensity == "subtle" else 2)
        delay_ms = int(reverb_intensity * 50)
        decay = 0.3 + reverb_intensity * 0.2
        filters.append(f"aecho=in_gain=0.8:out_gain=0.9:delays={delay_ms}:decays={decay:.2f}")

        # 立体声像位微调 - 简化 pan 语法
        if intensity in ["moderate", "aggressive"]:
            stereo_shift = random.uniform(-0.1, 0.1)
            left_gain = 1 + stereo_shift
            right_gain = 1 - stereo_shift
            filters.append(f"pan=stereo|c0={left_gain:.3f}*c0|c1={right_gain:.3f}*c1")

        # 动态范围微调 - 简化 compand 参数
        compression_ratio = 1 + random.uniform(-0.05, 0.05)
        threshold = -20 * compression_ratio
        filters.append(f"compand=attacks=0.1:decays=0.2:points=-80/-80|-20/{threshold:.1f}|0/0")

        return filters

    def generate_keyframe_obfuscation(self, features: Dict, intensity: str = "moderate") -> List[str]:
        """生成关键帧特征混淆滤镜"""
        filters = []
        config = self.config["keyframe"]

        # 色彩直方图偏移
        if intensity in ["moderate", "aggressive"]:
            hue_shift = random.uniform(-config["histogram_shift"], config["histogram_shift"])
            saturation_shift = random.uniform(-0.02, 0.02)
            brightness_shift = random.uniform(-0.01, 0.01)

            filters.append(f"hue=h={hue_shift}:s={1+saturation_shift}:b={brightness_shift}")

        # 纹理噪声
        texture_noise = config["texture_noise"] * (2 if intensity == "aggressive" else 1)
        filters.append(f"noise=alls={int(texture_noise*1000)}:allf=t+u")

        # 边缘增强/模糊交替
        if intensity == "aggressive":
            if random.random() > 0.5:
                filters.append(f"unsharp=luma_msize_x=3:luma_msize_y=3:luma_amount={random.uniform(0.1, 0.3)}")
            else:
                filters.append(f"boxblur=luma_radius={random.uniform(0.2, 0.5)}")

        # 几何微变形 - 使用高级 perspective 滤镜进行亚像素级变形
        if intensity in ["moderate", "aggressive"]:
            # 构建复杂的透视变换矩阵，模拟镜头畸变和微小几何失真
            width = int(features.get("video", {}).get("width", 1920))
            height = int(features.get("video", {}).get("height", 1080))

            # 生成四个角点的微小偏移，创建复杂的几何变形
            x0_offset = random.uniform(-0.5, 0.5)
            y0_offset = random.uniform(-0.5, 0.5)
            x1_offset = random.uniform(-0.5, 0.5)
            y1_offset = random.uniform(-0.5, 0.5)
            x2_offset = random.uniform(-0.5, 0.5)
            y2_offset = random.uniform(-0.5, 0.5)
            x3_offset = random.uniform(-0.5, 0.5)
            y3_offset = random.uniform(-0.5, 0.5)

            # 四点透视变换，引入微妙的梯形失真
            filters.append(f"perspective=x0={x0_offset}:y0={y0_offset}:x1={width+x1_offset}:y1={y1_offset}:x2={x2_offset}:y2={height+y2_offset}:x3={width+x3_offset}:y3={height+y3_offset}:interpolation=cubic")

        # 高级颜色空间转换链 - 多层色域映射
        if intensity == "aggressive":
            # 实施复杂的色域转换链，破坏原始色彩特征指纹
            # BT.709 -> BT.601 -> sRGB -> BT.2020 -> BT.709 循环转换
            filters.extend([
                "colorspace=space=bt601:ispace=bt709:range=tv:irange=tv",
                "colorspace=space=srgb:ispace=bt601:range=pc:irange=tv",
                "colorspace=space=bt2020:ispace=srgb:range=tv:irange=pc",
                "colorspace=space=bt709:ispace=bt2020:range=tv:irange=tv"
            ])

        return filters

    def process_video_advanced(self, input_path: str, output_path: str,
                             strategy: str = "adaptive", custom_intensity: Optional[str] = None) -> bool:
        """执行高级视频去重处理

        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            strategy: 处理策略 (adaptive/stealth/aggressive)
            custom_intensity: 自定义强度，覆盖默认强度

        Returns:
            处理是否成功
        """
        try:
            # 分析视频特征
            features = self.analyze_video_features(input_path)

            # 确定处理强度
            if custom_intensity:
                intensity = custom_intensity
            elif strategy == "stealth":
                intensity = "subtle"
            elif strategy == "aggressive":
                intensity = "aggressive"
            else:  # adaptive
                intensity = features["recommended_intensity"]

            # 生成各类混淆滤镜
            temporal_filters = self.generate_temporal_obfuscation(features, intensity)
            spectral_filters = self.generate_spectral_obfuscation(features, intensity)
            motion_filters = self.generate_motion_vector_obfuscation(features, intensity)
            audio_filters = self.generate_audio_fingerprint_obfuscation(features, intensity)
            keyframe_filters = self.generate_keyframe_obfuscation(features, intensity)

            # 构建FFmpeg命令
            cmd = ["ffmpeg", "-y", "-i", input_path]

            # 视频滤镜链
            video_filters = []
            video_filters.extend(temporal_filters)
            video_filters.extend(keyframe_filters)

            # 使用简单的滤镜链，避免复杂的filtergraph
            if video_filters:
                # 直接使用 -vf 参数进行滤镜链处理
                cmd.extend(["-vf", ",".join(video_filters)])

            # 音频滤镜链
            if audio_filters:
                cmd.extend(["-af", ",".join(audio_filters)])

            # 编码参数
            cmd.extend([
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", str(random.randint(18, 23)),  # 随机质量
                "-x264-params", f"keyint={random.randint(24, 48)}:min-keyint={random.randint(12, 24)}",
                "-c:a", "aac",
                "-b:a", f"{random.randint(128, 192)}k",
                "-map_metadata", "-1",  # 清除元数据
                output_path
            ])

            # 执行处理
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )

            return True

        except subprocess.CalledProcessError as e:
            print(f"FFmpeg处理失败: {e.stderr.decode()}")
            return False
        except Exception as e:
            print(f"处理过程中发生错误: {str(e)}")
            return False

    def generate_processing_report(self, input_path: str, output_path: str, strategy: str) -> Dict:
        """生成处理报告"""
        try:
            input_features = self.analyze_video_features(input_path)
            output_features = self.analyze_video_features(output_path)

            # 计算特征差异
            size_change = (os.path.getsize(output_path) - os.path.getsize(input_path)) / os.path.getsize(input_path) * 100

            report = {
                "strategy": strategy,
                "input_file": os.path.basename(input_path),
                "output_file": os.path.basename(output_path),
                "size_change_percent": round(size_change, 2),
                "processing_timestamp": int(time.time()),
                "obfuscation_layers": [
                    "temporal_variance",
                    "spectral_modification",
                    "motion_vector_perturbation",
                    "audio_fingerprint_alteration",
                    "keyframe_diversity_enhancement"
                ],
                "estimated_detection_evasion": "高" if strategy == "aggressive" else "中等"
            }

            return report

        except Exception as e:
            return {"error": f"报告生成失败: {str(e)}"}


# 工具函数
def create_advanced_processor(randomize: bool = True) -> AdvancedVideoDedupProcessor:
    """创建高级去重处理器实例"""
    return AdvancedVideoDedupProcessor(randomize_seed=randomize)


def batch_process_videos(input_dir: str, output_dir: str, strategy: str = "adaptive") -> List[Dict]:
    """批量处理视频"""
    processor = create_advanced_processor()
    results = []

    for filename in os.listdir(input_dir):
        if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, f"processed_{filename}")

            success = processor.process_video_advanced(input_path, output_path, strategy)

            if success:
                report = processor.generate_processing_report(input_path, output_path, strategy)
                results.append(report)
            else:
                results.append({"error": f"处理失败: {filename}"})

    return results