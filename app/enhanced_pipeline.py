"""
增强反检测流水线 - Enhanced Anti-Detection Pipeline

集成所有最新的对抗模块：
- 视觉特征增强器
- 音频隐写术增强器
- 智能策略选择器
- 原有的所有模块

提供更强大、更智能的视频反查重处理能力
"""

import os
import json
import time
import random
import subprocess
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict

# 导入原有模块
from .temporal_obfuscator import TemporalObfuscator
from .spectral_evader import SpectralEvader
from .motion_vector_perturber import MotionVectorPerturber
from .audio_fingerprint_modifier import AudioFingerprintModifier
from .keyframe_diversifier import KeyframeDiversifier

# 导入新增模块
from .visual_features_enhancer import VisualFeaturesEnhancer
from .audio_steganography_enhancer import AudioSteganographyEnhancer
from .intelligent_strategy_selector import IntelligentStrategySelector


@dataclass
class EnhancedProcessingProfile:
    """增强处理配置"""
    name: str
    description: str

    # 原有配置
    temporal_intensity: str
    spectral_strategy: str
    motion_obfuscation_level: str
    audio_strategy: str
    keyframe_strategy: str

    # 新增配置
    visual_enhancement_strategy: str
    audio_steganography_strategy: str
    enable_intelligent_selection: bool = True

    # 性能配置
    enable_gpu_acceleration: bool = False
    processing_priority: str = "balanced"  # fast/balanced/quality


class EnhancedAntiDetectionPipeline:
    """增强反检测流水线"""

    def __init__(self, config: Dict = None):
        """初始化增强流水线

        Args:
            config: 配置参数
        """
        self.config = config or {}

        # 初始化原有模块
        self.temporal_obfuscator = TemporalObfuscator()
        self.spectral_evader = SpectralEvader()
        self.motion_perturber = MotionVectorPerturber()
        self.audio_modifier = AudioFingerprintModifier()
        self.keyframe_diversifier = KeyframeDiversifier()

        # 初始化新增模块
        self.visual_enhancer = VisualFeaturesEnhancer()
        self.audio_stego_enhancer = AudioSteganographyEnhancer()
        self.strategy_selector = IntelligentStrategySelector()

        # 创建增强处理配置
        self.processing_profiles = self._create_enhanced_profiles()

    def _create_enhanced_profiles(self) -> Dict[str, EnhancedProcessingProfile]:
        """创建增强处理配置"""
        return {
            "douyin_stealth_plus": EnhancedProcessingProfile(
                name="抖音隐蔽增强模式",
                description="在隐蔽模式基础上增加视觉和音频隐写术",
                temporal_intensity="low",
                spectral_strategy="stealth",
                motion_obfuscation_level="minimal",
                audio_strategy="stealth",
                keyframe_strategy="minimal",
                visual_enhancement_strategy="minimal",
                audio_steganography_strategy="minimal",
                enable_intelligent_selection=True
            ),
            "douyin_standard_plus": EnhancedProcessingProfile(
                name="抖音标准增强模式",
                description="标准模式 + 视觉增强 + 音频隐写",
                temporal_intensity="medium",
                spectral_strategy="moderate",
                motion_obfuscation_level="balanced",
                audio_strategy="balanced",
                keyframe_strategy="balanced",
                visual_enhancement_strategy="balanced",
                audio_steganography_strategy="balanced",
                enable_intelligent_selection=True
            ),
            "douyin_aggressive_plus": EnhancedProcessingProfile(
                name="抖音激进增强模式",
                description="激进模式 + 全面视觉增强 + 综合音频隐写",
                temporal_intensity="high",
                spectral_strategy="comprehensive",
                motion_obfuscation_level="comprehensive",
                audio_strategy="comprehensive",
                keyframe_strategy="comprehensive",
                visual_enhancement_strategy="comprehensive",
                audio_steganography_strategy="comprehensive",
                enable_intelligent_selection=True
            ),
            "douyin_extreme_plus": EnhancedProcessingProfile(
                name="抖音极限增强模式",
                description="极限模式 + 最大视觉对抗 + 最大音频隐写",
                temporal_intensity="high",
                spectral_strategy="extreme",
                motion_obfuscation_level="extreme",
                audio_strategy="extreme",
                keyframe_strategy="maximum",
                visual_enhancement_strategy="maximum",
                audio_steganography_strategy="maximum",
                enable_intelligent_selection=True
            ),
            "intelligent_auto": EnhancedProcessingProfile(
                name="智能自动模式",
                description="基于视频特征自动选择最优策略组合",
                temporal_intensity="adaptive",
                spectral_strategy="adaptive",
                motion_obfuscation_level="adaptive",
                audio_strategy="adaptive",
                keyframe_strategy="adaptive",
                visual_enhancement_strategy="adaptive",
                audio_steganography_strategy="adaptive",
                enable_intelligent_selection=True
            )
        }

    def analyze_video_comprehensive(self, input_path: str) -> Dict:
        """综合分析视频特征

        Args:
            input_path: 输入视频路径

        Returns:
            综合分析结果
        """
        try:
            # 使用ffprobe获取详细信息
            probe_cmd = [
                "ffprobe", "-v", "quiet", "-print_format", "json",
                "-show_format", "-show_streams",
                input_path
            ]

            result = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
            probe_data = json.loads(result.stdout)

            # 提取流信息
            format_info = probe_data.get("format", {})
            video_stream = None
            audio_stream = None

            for stream in probe_data.get("streams", []):
                if stream["codec_type"] == "video" and video_stream is None:
                    video_stream = stream
                elif stream["codec_type"] == "audio" and audio_stream is None:
                    audio_stream = stream

            # 构建基本信息
            video_info = {
                "width": int(video_stream.get("width", 1920)) if video_stream else 1920,
                "height": int(video_stream.get("height", 1080)) if video_stream else 1080,
                "fps": eval(video_stream.get("r_frame_rate", "25/1")) if video_stream else 25,
                "duration": float(format_info.get("duration", 60)),
                "bitrate": int(format_info.get("bit_rate", 2000000)),
                "codec": video_stream.get("codec_name") if video_stream else "h264"
            }

            audio_info = {
                "sample_rate": int(audio_stream.get("sample_rate", 48000)) if audio_stream else 48000,
                "channels": int(audio_stream.get("channels", 2)) if audio_stream else 2,
                "codec": audio_stream.get("codec_name") if audio_stream else "aac",
                "duration": float(format_info.get("duration", 60))
            }

            # 使用智能选择器进行深度分析
            complexity = self.strategy_selector.analyze_video_complexity(video_info)
            content_type = self.strategy_selector.detect_content_type(video_info, audio_info)
            risk = self.strategy_selector.assess_detection_risk(video_info, audio_info, "douyin")

            return {
                "video_info": video_info,
                "audio_info": audio_info,
                "complexity_analysis": complexity,
                "content_type": content_type,
                "risk_assessment": risk,
                "probe_data": probe_data
            }

        except Exception as e:
            print(f"视频分析失败: {e}")
            # 返回默认值
            return {
                "video_info": {"width": 1920, "height": 1080, "fps": 25, "duration": 60, "bitrate": 2000000},
                "audio_info": {"sample_rate": 48000, "channels": 2, "duration": 60},
                "complexity_analysis": {"overall_complexity": 0.5},
                "content_type": "mixed",
                "risk_assessment": {"risk_level": "medium", "risk_score": 0.5}
            }

    def generate_enhanced_processing_config(self, profile: EnhancedProcessingProfile,
                                           analysis: Dict) -> Dict:
        """生成增强处理配置

        Args:
            profile: 处理配置文件
            analysis: 视频分析结果

        Returns:
            完整的处理配置
        """
        video_info = analysis["video_info"]
        audio_info = analysis["audio_info"]

        config = {
            "temporal": {},
            "spectral": {},
            "motion": {},
            "audio": {},
            "keyframe": {},
            "visual_enhancement": {},  # 新增
            "audio_steganography": {},  # 新增
            "encoding": {}
        }

        # 智能策略选择
        if profile.enable_intelligent_selection:
            recommendation = self.strategy_selector.select_optimal_strategy(
                video_info, audio_info, "douyin"
            )

            # 根据推荐调整策略
            if profile.temporal_intensity == "adaptive":
                intensity_map = {
                    "douyin_stealth": "low",
                    "douyin_standard": "medium",
                    "douyin_aggressive": "high",
                    "douyin_extreme": "high"
                }
                profile.temporal_intensity = intensity_map.get(
                    recommendation.strategy_name, "medium"
                )

        # 生成原有模块配置
        config["temporal"] = {
            "intensity": profile.temporal_intensity,
            "filters": self.temporal_obfuscator.apply_advanced_temporal_obfuscation(
                video_info, profile.temporal_intensity
            )
        }

        config["spectral"] = {
            "strategy": profile.spectral_strategy,
            "filters": self.spectral_evader.apply_spectral_obfuscation(
                audio_info, profile.spectral_strategy
            )
        }

        config["motion"] = self.motion_perturber.apply_motion_vector_obfuscation(
            video_info, profile.motion_obfuscation_level
        )

        config["audio"] = {
            "strategy": profile.audio_strategy,
            "filters": self.audio_modifier.apply_audio_fingerprint_obfuscation(
                audio_info, profile.audio_strategy
            )
        }

        config["keyframe"] = self.keyframe_diversifier.apply_keyframe_diversification(
            video_info, profile.keyframe_strategy
        )

        # 生成新增模块配置
        config["visual_enhancement"] = self.visual_enhancer.apply_comprehensive_visual_enhancement(
            video_info, profile.visual_enhancement_strategy
        )

        config["audio_steganography"] = self.audio_stego_enhancer.apply_comprehensive_audio_steganography(
            audio_info, profile.audio_steganography_strategy
        )

        return config

    def execute_enhanced_processing(self, input_path: str, output_path: str,
                                   processing_config: Dict) -> bool:
        """执行增强处理

        Args:
            input_path: 输入路径
            output_path: 输出路径
            processing_config: 处理配置

        Returns:
            是否成功
        """
        try:
            # 构建FFmpeg命令
            cmd = ["ffmpeg", "-y", "-i", input_path]

            # 合并所有视频滤镜
            video_filters = []
            video_filters.extend(processing_config["temporal"]["filters"])
            video_filters.extend(processing_config["keyframe"]["video_filters"])
            video_filters.extend(processing_config["visual_enhancement"]["video_filters"])

            if video_filters:
                cmd.extend(["-vf", ",".join(video_filters)])

            # 合并所有音频滤镜
            audio_filters = []
            audio_filters.extend(processing_config["spectral"]["filters"])
            audio_filters.extend(processing_config["audio"]["filters"])
            audio_filters.extend(processing_config["audio_steganography"]["audio_filters"])

            if audio_filters:
                cmd.extend(["-af", ",".join(audio_filters)])

            # 添加编码参数
            motion_config = processing_config["motion"]
            x264_params = motion_config.get("x264_params", "")
            preset = motion_config.get("codec_params", {}).get("preset", "medium")

            # GPU加速支持
            if self.config.get("enable_gpu_acceleration", False):
                # 检测可用的硬件加速
                if os.path.exists("/dev/nvidia0"):  # NVIDIA GPU
                    cmd.extend(["-hwaccel", "cuda", "-c:v", "h264_nvenc"])
                else:
                    cmd.extend(["-c:v", "libx264"])
            else:
                cmd.extend(["-c:v", "libx264"])

            cmd.extend([
                "-preset", preset,
                "-x264-params", x264_params,
                "-c:a", "aac",
                "-b:a", "192k",
                "-map_metadata", "-1",
                output_path
            ])

            # 执行处理
            print(f"执行增强处理: {' '.join(cmd[:8])}...")
            result = subprocess.run(cmd, capture_output=True, check=True)
            return True

        except subprocess.CalledProcessError as e:
            print(f"处理失败: {e.stderr.decode() if e.stderr else str(e)}")
            return False
        except Exception as e:
            print(f"处理过程发生错误: {str(e)}")
            return False

    def process_with_enhanced_profile(self, input_path: str, output_path: str,
                                     profile_name: str = "intelligent_auto") -> Dict:
        """使用增强配置处理视频

        Args:
            input_path: 输入路径
            output_path: 输出路径
            profile_name: 配置名称

        Returns:
            处理结果
        """
        start_time = time.time()

        # 获取配置
        if profile_name not in self.processing_profiles:
            raise ValueError(f"未知的处理配置: {profile_name}")

        profile = self.processing_profiles[profile_name]

        # 综合分析视频
        analysis = self.analyze_video_comprehensive(input_path)

        # 生成处理配置
        processing_config = self.generate_enhanced_processing_config(profile, analysis)

        # 执行处理
        success = self.execute_enhanced_processing(input_path, output_path, processing_config)

        # 生成报告
        processing_time = time.time() - start_time

        return {
            "success": success,
            "profile_used": asdict(profile),
            "video_analysis": analysis,
            "processing_config": {
                "total_video_filters": len(processing_config["temporal"]["filters"]) +
                                     len(processing_config["keyframe"]["video_filters"]) +
                                     len(processing_config["visual_enhancement"]["video_filters"]),
                "total_audio_filters": len(processing_config["spectral"]["filters"]) +
                                     len(processing_config["audio"]["filters"]) +
                                     len(processing_config["audio_steganography"]["audio_filters"]),
                "techniques_applied": {
                    "temporal": True,
                    "spectral": True,
                    "motion_vector": True,
                    "audio_fingerprint": True,
                    "keyframe": True,
                    "visual_enhancement": True,
                    "audio_steganography": True
                }
            },
            "processing_time": processing_time,
            "effectiveness_estimate": self._estimate_comprehensive_effectiveness(processing_config)
        }

    def _estimate_comprehensive_effectiveness(self, config: Dict) -> Dict:
        """评估综合效果

        Args:
            config: 处理配置

        Returns:
            效果评估
        """
        # 计算各维度效果
        effectiveness = {
            "temporal_evasion": 0.0,
            "spectral_evasion": 0.0,
            "motion_vector_evasion": 0.0,
            "audio_fingerprint_evasion": 0.0,
            "keyframe_evasion": 0.0,
            "visual_feature_evasion": 0.0,  # 新增
            "audio_steganography_evasion": 0.0,  # 新增
            "overall_score": 0.0
        }

        # 原有维度
        effectiveness["temporal_evasion"] = min(1.0, len(config["temporal"]["filters"]) * 0.15)
        effectiveness["spectral_evasion"] = min(1.0, len(config["spectral"]["filters"]) * 0.12)
        effectiveness["motion_vector_evasion"] = config["motion"].get("complexity_score", 0.5)
        effectiveness["audio_fingerprint_evasion"] = min(1.0, len(config["audio"]["filters"]) * 0.1)
        effectiveness["keyframe_evasion"] = config["keyframe"].get("diversification_score", 0.5)

        # 新增维度
        effectiveness["visual_feature_evasion"] = config["visual_enhancement"].get("enhancement_score", 0.0)
        effectiveness["audio_steganography_evasion"] = config["audio_steganography"].get("steganography_score", 0.0)

        # 综合评分（新增维度占20%权重）
        effectiveness["overall_score"] = (
            effectiveness["temporal_evasion"] * 0.15 +
            effectiveness["spectral_evasion"] * 0.15 +
            effectiveness["motion_vector_evasion"] * 0.20 +
            effectiveness["audio_fingerprint_evasion"] * 0.10 +
            effectiveness["keyframe_evasion"] * 0.15 +
            effectiveness["visual_feature_evasion"] * 0.15 +
            effectiveness["audio_steganography_evasion"] * 0.10
        )

        return effectiveness


def create_enhanced_pipeline(config: Dict = None) -> EnhancedAntiDetectionPipeline:
    """创建增强流水线实例"""
    return EnhancedAntiDetectionPipeline(config)


def process_video_enhanced(input_path: str, output_path: str,
                          mode: str = "intelligent_auto",
                          platform: str = "douyin") -> Dict:
    """增强视频处理便捷函数

    Args:
        input_path: 输入路径
        output_path: 输出路径
        mode: 处理模式
        platform: 目标平台

    Returns:
        处理结果
    """
    pipeline = create_enhanced_pipeline()

    # 模式映射
    mode_map = {
        "stealth": "douyin_stealth_plus",
        "standard": "douyin_standard_plus",
        "aggressive": "douyin_aggressive_plus",
        "extreme": "douyin_extreme_plus",
        "intelligent_auto": "intelligent_auto"
    }

    profile_name = mode_map.get(mode, "intelligent_auto")

    return pipeline.process_with_enhanced_profile(input_path, output_path, profile_name)
