"""
综合反检测流水线 - Anti-Detection Pipeline

整合所有反重复检测模块，提供统一的处理接口，
针对抖音等大平台的多维特征检测系统进行全方位对抗。
"""

import os
import json
import time
import random
import subprocess
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict

from .advanced_dedup import AdvancedVideoDedupProcessor
from .temporal_obfuscator import TemporalObfuscator
from .spectral_evader import SpectralEvader
from .motion_vector_perturber import MotionVectorPerturber
from .audio_fingerprint_modifier import AudioFingerprintModifier
from .keyframe_diversifier import KeyframeDiversifier


@dataclass
class ProcessingProfile:
    """处理配置文件"""
    name: str
    description: str
    temporal_intensity: str
    spectral_strategy: str
    motion_obfuscation_level: str
    audio_strategy: str
    keyframe_strategy: str
    randomization_seed: Optional[int] = None
    custom_params: Dict[str, Any] = None


class AntiDetectionPipeline:
    """综合反检测流水线"""

    def __init__(self, config: Dict = None):
        """初始化反检测流水线

        Args:
            config: 配置参数
        """
        self.config = config or {}

        # 初始化各个处理模块
        self.advanced_processor = AdvancedVideoDedupProcessor(randomize_seed=True)
        self.temporal_obfuscator = TemporalObfuscator()
        self.spectral_evader = SpectralEvader()
        self.motion_perturber = MotionVectorPerturber()
        self.audio_modifier = AudioFingerprintModifier()
        self.keyframe_diversifier = KeyframeDiversifier()

        # 预定义处理配置
        self.processing_profiles = self._create_processing_profiles()

    def _create_processing_profiles(self) -> Dict[str, ProcessingProfile]:
        """创建预定义处理配置"""
        return {
            "douyin_stealth": ProcessingProfile(
                name="抖音隐蔽模式",
                description="针对抖音的隐蔽对抗策略，最小化可察觉变化",
                temporal_intensity="low",
                spectral_strategy="stealth",
                motion_obfuscation_level="minimal",
                audio_strategy="stealth",
                keyframe_strategy="minimal"
            ),
            "douyin_standard": ProcessingProfile(
                name="抖音标准模式",
                description="平衡效果和质量的标准对抗策略",
                temporal_intensity="medium",
                spectral_strategy="moderate",
                motion_obfuscation_level="balanced",
                audio_strategy="balanced",
                keyframe_strategy="balanced"
            ),
            "douyin_aggressive": ProcessingProfile(
                name="抖音激进模式",
                description="高强度对抗策略，针对严格检测环境",
                temporal_intensity="high",
                spectral_strategy="comprehensive",
                motion_obfuscation_level="comprehensive",
                audio_strategy="comprehensive",
                keyframe_strategy="comprehensive"
            ),
            "douyin_extreme": ProcessingProfile(
                name="抖音极限模式",
                description="最大程度对抗策略，适用于极高风险场景",
                temporal_intensity="high",
                spectral_strategy="extreme",
                motion_obfuscation_level="extreme",
                audio_strategy="extreme",
                keyframe_strategy="maximum"
            ),
            "universal_adaptive": ProcessingProfile(
                name="通用自适应模式",
                description="根据视频特征自动调整的通用策略",
                temporal_intensity="adaptive",
                spectral_strategy="adaptive",
                motion_obfuscation_level="adaptive",
                audio_strategy="adaptive",
                keyframe_strategy="adaptive"
            )
        }

    def analyze_video_characteristics(self, input_path: str) -> Dict:
        """分析视频特征以确定最佳处理策略

        Args:
            input_path: 输入视频路径

        Returns:
            视频特征分析结果
        """
        try:
            # 使用ffprobe获取详细视频信息
            probe_cmd = [
                "ffprobe", "-v", "quiet", "-print_format", "json",
                "-show_format", "-show_streams", "-show_frames",
                "-select_streams", "v:0", "-count_frames",
                input_path
            ]

            result = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
            probe_data = json.loads(result.stdout)

            # 提取关键特征
            format_info = probe_data.get("format", {})
            video_stream = None
            audio_stream = None

            for stream in probe_data.get("streams", []):
                if stream["codec_type"] == "video" and video_stream is None:
                    video_stream = stream
                elif stream["codec_type"] == "audio" and audio_stream is None:
                    audio_stream = stream

            # 计算复杂度特征
            duration = float(format_info.get("duration", 0))
            bitrate = int(format_info.get("bit_rate", 0))
            size = int(format_info.get("size", 0))

            width = int(video_stream.get("width", 0)) if video_stream else 0
            height = int(video_stream.get("height", 0)) if video_stream else 0
            fps = eval(video_stream.get("r_frame_rate", "25/1")) if video_stream else 25

            # 分析复杂度
            resolution_complexity = "high" if width * height > 1920 * 1080 else "medium" if width * height > 1280 * 720 else "low"
            duration_complexity = "high" if duration > 300 else "medium" if duration > 60 else "low"
            bitrate_complexity = "high" if bitrate > 5000000 else "medium" if bitrate > 2000000 else "low"

            return {
                "basic_info": {
                    "duration": duration,
                    "width": width,
                    "height": height,
                    "fps": fps,
                    "bitrate": bitrate,
                    "size": size,
                    "video_codec": video_stream.get("codec_name") if video_stream else None,
                    "audio_codec": audio_stream.get("codec_name") if audio_stream else None,
                    "audio_sample_rate": int(audio_stream.get("sample_rate", 44100)) if audio_stream else 44100,
                    "audio_channels": int(audio_stream.get("channels", 2)) if audio_stream else 2
                },
                "complexity_analysis": {
                    "resolution": resolution_complexity,
                    "duration": duration_complexity,
                    "bitrate": bitrate_complexity,
                    "overall": self._calculate_overall_complexity(resolution_complexity, duration_complexity, bitrate_complexity)
                },
                "recommended_profile": self._recommend_processing_profile(resolution_complexity, duration_complexity, bitrate_complexity),
                "risk_assessment": self._assess_detection_risk(video_stream, audio_stream, format_info)
            }

        except Exception as e:
            print(f"视频分析失败: {e}")
            # 返回默认值
            return {
                "basic_info": {"duration": 60, "width": 1920, "height": 1080, "fps": 25, "bitrate": 2000000},
                "complexity_analysis": {"overall": "medium"},
                "recommended_profile": "douyin_standard",
                "risk_assessment": {"level": "medium", "factors": ["分析失败，使用默认配置"]}
            }

    def _calculate_overall_complexity(self, resolution: str, duration: str, bitrate: str) -> str:
        """计算整体复杂度"""
        complexity_scores = {"low": 1, "medium": 2, "high": 3}
        total_score = complexity_scores[resolution] + complexity_scores[duration] + complexity_scores[bitrate]

        if total_score >= 8:
            return "high"
        elif total_score >= 5:
            return "medium"
        else:
            return "low"

    def _recommend_processing_profile(self, resolution: str, duration: str, bitrate: str) -> str:
        """推荐处理配置"""
        complexity = self._calculate_overall_complexity(resolution, duration, bitrate)

        if complexity == "high":
            return "douyin_stealth"  # 高复杂度视频用隐蔽模式避免过度处理
        elif complexity == "medium":
            return "douyin_standard"  # 中等复杂度用标准模式
        else:
            return "douyin_aggressive"  # 低复杂度可以用更激进的处理

    def _assess_detection_risk(self, video_stream: Dict, audio_stream: Dict, format_info: Dict) -> Dict:
        """评估检测风险"""
        risk_factors = []
        risk_level = 0

        # 检查常见的高风险特征
        if video_stream:
            # 高分辨率视频更容易被检测
            if int(video_stream.get("width", 0)) >= 1920:
                risk_factors.append("高分辨率视频")
                risk_level += 1

            # 高码率视频特征更明显
            bitrate = int(format_info.get("bit_rate", 0))
            if bitrate > 5000000:
                risk_factors.append("高码率视频")
                risk_level += 1

        # 音频特征
        if audio_stream:
            if int(audio_stream.get("sample_rate", 0)) >= 48000:
                risk_factors.append("高质量音频")
                risk_level += 0.5

        # 视频时长
        duration = float(format_info.get("duration", 0))
        if duration > 300:
            risk_factors.append("长视频内容")
            risk_level += 0.5

        # 确定风险级别
        if risk_level >= 2.5:
            level = "high"
        elif risk_level >= 1.5:
            level = "medium"
        else:
            level = "low"

        return {
            "level": level,
            "score": risk_level,
            "factors": risk_factors
        }

    def process_with_profile(self, input_path: str, output_path: str,
                           profile_name: str, custom_params: Dict = None) -> Dict:
        """使用指定配置处理视频

        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            profile_name: 处理配置名称
            custom_params: 自定义参数

        Returns:
            处理结果报告
        """
        start_time = time.time()

        # 获取处理配置
        if profile_name not in self.processing_profiles:
            raise ValueError(f"未知的处理配置: {profile_name}")

        profile = self.processing_profiles[profile_name]

        # 分析视频特征
        video_analysis = self.analyze_video_characteristics(input_path)

        # 生成处理参数
        processing_config = self._generate_processing_config(profile, video_analysis, custom_params)

        # 执行多维特征处理
        success = self._execute_comprehensive_processing(input_path, output_path, processing_config)

        # 生成处理报告
        processing_time = time.time() - start_time

        return {
            "success": success,
            "profile_used": asdict(profile),
            "input_analysis": video_analysis,
            "processing_config": processing_config,
            "processing_time": processing_time,
            "output_stats": self._get_output_statistics(input_path, output_path) if success else None,
            "effectiveness_estimate": self._estimate_effectiveness(processing_config) if success else None
        }

    def _generate_processing_config(self, profile: ProcessingProfile,
                                  video_analysis: Dict, custom_params: Dict = None) -> Dict:
        """生成综合处理配置"""
        basic_info = video_analysis["basic_info"]

        config = {
            "temporal": {},
            "spectral": {},
            "motion": {},
            "audio": {},
            "keyframe": {},
            "encoding": {}
        }

        # 自适应参数调整
        if "adaptive" in [profile.temporal_intensity, profile.spectral_strategy,
                          profile.motion_obfuscation_level, profile.audio_strategy,
                          profile.keyframe_strategy]:
            complexity = video_analysis["complexity_analysis"]["overall"]
            risk_level = video_analysis["risk_assessment"]["level"]

            # 根据复杂度和风险调整强度
            if complexity == "high" or risk_level == "high":
                adaptive_intensity = "low"  # 高复杂度或高风险用低强度
            elif complexity == "low" and risk_level == "low":
                adaptive_intensity = "high"  # 低复杂度低风险用高强度
            else:
                adaptive_intensity = "medium"

            # 替换自适应配置
            if profile.temporal_intensity == "adaptive":
                profile.temporal_intensity = adaptive_intensity
            if profile.spectral_strategy == "adaptive":
                profile.spectral_strategy = "stealth" if adaptive_intensity == "low" else "comprehensive"
            if profile.motion_obfuscation_level == "adaptive":
                profile.motion_obfuscation_level = "minimal" if adaptive_intensity == "low" else "comprehensive"
            if profile.audio_strategy == "adaptive":
                profile.audio_strategy = "stealth" if adaptive_intensity == "low" else "comprehensive"
            if profile.keyframe_strategy == "adaptive":
                profile.keyframe_strategy = "minimal" if adaptive_intensity == "low" else "comprehensive"

        # 生成时序混淆配置
        config["temporal"] = {
            "intensity": profile.temporal_intensity,
            "filters": self.temporal_obfuscator.apply_advanced_temporal_obfuscation(basic_info, profile.temporal_intensity)
        }

        # 生成频谱逃避配置
        config["spectral"] = {
            "strategy": profile.spectral_strategy,
            "filters": self.spectral_evader.apply_spectral_obfuscation(basic_info, profile.spectral_strategy)
        }

        # 生成运动矢量扰动配置
        config["motion"] = self.motion_perturber.apply_motion_vector_obfuscation(
            basic_info, profile.motion_obfuscation_level
        )

        # 生成音频指纹修改配置
        config["audio"] = {
            "strategy": profile.audio_strategy,
            "filters": self.audio_modifier.apply_audio_fingerprint_obfuscation(
                basic_info, profile.audio_strategy
            )
        }

        # 生成关键帧多样化配置
        config["keyframe"] = self.keyframe_diversifier.apply_keyframe_diversification(
            basic_info, profile.keyframe_strategy
        )

        # 整合自定义参数
        if custom_params:
            for key, value in custom_params.items():
                if key in config:
                    config[key].update(value)

        return config

    def _execute_comprehensive_processing(self, input_path: str, output_path: str,
                                        processing_config: Dict) -> bool:
        """执行综合处理"""
        try:
            # 构建FFmpeg命令
            cmd = ["ffmpeg", "-y", "-i", input_path]

            # 添加视频滤镜链
            video_filters = []
            video_filters.extend(processing_config["temporal"]["filters"])
            video_filters.extend(processing_config["keyframe"]["video_filters"])

            if video_filters:
                cmd.extend(["-vf", ",".join(video_filters)])

            # 添加音频滤镜链
            audio_filters = []
            audio_filters.extend(processing_config["spectral"]["filters"])
            audio_filters.extend(processing_config["audio"]["filters"])

            if audio_filters:
                cmd.extend(["-af", ",".join(audio_filters)])

            # 添加编码参数
            motion_config = processing_config["motion"]
            x264_params = motion_config.get("x264_params", "")

            cmd.extend([
                "-c:v", "libx264",
                "-preset", motion_config.get("codec_params", {}).get("preset", "medium"),
                "-x264-params", x264_params,
                "-c:a", "aac",
                "-b:a", "192k",
                "-map_metadata", "-1",  # 清除元数据
                output_path
            ])

            # 执行处理
            result = subprocess.run(cmd, capture_output=True, check=True)
            return True

        except subprocess.CalledProcessError as e:
            print(f"视频处理失败: {e.stderr.decode()}")
            return False
        except Exception as e:
            print(f"处理过程中发生错误: {str(e)}")
            return False

    def _get_output_statistics(self, input_path: str, output_path: str) -> Dict:
        """获取输出统计信息"""
        try:
            input_size = os.path.getsize(input_path)
            output_size = os.path.getsize(output_path)
            size_change = ((output_size - input_size) / input_size) * 100

            return {
                "input_size_mb": round(input_size / (1024 * 1024), 2),
                "output_size_mb": round(output_size / (1024 * 1024), 2),
                "size_change_percent": round(size_change, 2),
                "compression_ratio": round(input_size / output_size, 3)
            }
        except Exception:
            return {}

    def _estimate_effectiveness(self, processing_config: Dict) -> Dict:
        """评估处理效果"""
        effectiveness = {
            "temporal_evasion": 0.0,
            "spectral_evasion": 0.0,
            "motion_vector_evasion": 0.0,
            "audio_fingerprint_evasion": 0.0,
            "keyframe_evasion": 0.0,
            "overall_score": 0.0
        }

        # 计算各维度逃避效果
        effectiveness["temporal_evasion"] = len(processing_config["temporal"]["filters"]) * 0.15
        effectiveness["spectral_evasion"] = len(processing_config["spectral"]["filters"]) * 0.12
        effectiveness["motion_vector_evasion"] = processing_config["motion"].get("complexity_score", 0.0)
        effectiveness["audio_fingerprint_evasion"] = len(processing_config["audio"]["filters"]) * 0.1
        effectiveness["keyframe_evasion"] = processing_config["keyframe"].get("diversification_score", 0.0)

        # 标准化评分
        for key in effectiveness:
            if key != "overall_score":
                effectiveness[key] = min(1.0, effectiveness[key])

        # 计算综合评分
        effectiveness["overall_score"] = sum([
            effectiveness["temporal_evasion"] * 0.2,
            effectiveness["spectral_evasion"] * 0.2,
            effectiveness["motion_vector_evasion"] * 0.25,
            effectiveness["audio_fingerprint_evasion"] * 0.15,
            effectiveness["keyframe_evasion"] * 0.2
        ])

        return effectiveness

    def batch_process(self, input_directory: str, output_directory: str,
                     profile_name: str = "douyin_standard") -> List[Dict]:
        """批量处理视频"""
        os.makedirs(output_directory, exist_ok=True)
        results = []

        video_extensions = ('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')

        for filename in os.listdir(input_directory):
            if filename.lower().endswith(video_extensions):
                input_path = os.path.join(input_directory, filename)
                output_filename = f"processed_{filename}"
                output_path = os.path.join(output_directory, output_filename)

                try:
                    result = self.process_with_profile(input_path, output_path, profile_name)
                    result["filename"] = filename
                    results.append(result)
                except Exception as e:
                    results.append({
                        "filename": filename,
                        "success": False,
                        "error": str(e)
                    })

        return results

    def get_profile_comparison(self) -> Dict:
        """获取所有配置的对比分析"""
        comparison = {}

        for name, profile in self.processing_profiles.items():
            comparison[name] = {
                "description": profile.description,
                "processing_intensity": self._calculate_profile_intensity(profile),
                "recommended_use_case": self._get_profile_use_case(profile),
                "expected_quality_retention": self._estimate_quality_retention(profile)
            }

        return comparison

    def _calculate_profile_intensity(self, profile: ProcessingProfile) -> str:
        """计算配置强度"""
        intensity_map = {"low": 1, "minimal": 1, "stealth": 1,
                        "medium": 2, "balanced": 2, "moderate": 2,
                        "high": 3, "comprehensive": 3, "strong": 3,
                        "extreme": 4, "maximum": 4}

        total_score = (
            intensity_map.get(profile.temporal_intensity, 2) +
            intensity_map.get(profile.spectral_strategy, 2) +
            intensity_map.get(profile.motion_obfuscation_level, 2) +
            intensity_map.get(profile.audio_strategy, 2) +
            intensity_map.get(profile.keyframe_strategy, 2)
        )

        avg_score = total_score / 5

        if avg_score <= 1.5:
            return "低强度"
        elif avg_score <= 2.5:
            return "中等强度"
        elif avg_score <= 3.5:
            return "高强度"
        else:
            return "极限强度"

    def _get_profile_use_case(self, profile: ProcessingProfile) -> str:
        """获取配置使用场景"""
        use_cases = {
            "douyin_stealth": "音质画质敏感的高价值内容",
            "douyin_standard": "一般商业内容和日常发布",
            "douyin_aggressive": "竞争激烈领域的重要内容",
            "douyin_extreme": "极高风险场景的关键内容",
            "universal_adaptive": "不确定平台检测强度的通用场景"
        }
        profile_parts = profile.name.split("_")
        return use_cases.get(profile_parts[1] if len(profile_parts) > 1 else profile.name, "未定义场景")

    def _estimate_quality_retention(self, profile: ProcessingProfile) -> str:
        """估计质量保持率"""
        intensity = self._calculate_profile_intensity(profile)

        quality_map = {
            "低强度": "98-99%",
            "中等强度": "95-97%",
            "高强度": "88-94%",
            "极限强度": "80-87%"
        }

        return quality_map.get(intensity, "未知")


def create_anti_detection_pipeline(config: Dict = None) -> AntiDetectionPipeline:
    """创建反检测流水线实例"""
    return AntiDetectionPipeline(config)


# 便捷函数
def process_video_for_douyin(input_path: str, output_path: str,
                           intensity: str = "standard") -> Dict:
    """专门针对抖音的视频处理快捷函数

    Args:
        input_path: 输入视频路径
        output_path: 输出视频路径
        intensity: 处理强度 (stealth/standard/aggressive/extreme)

    Returns:
        处理结果
    """
    pipeline = create_anti_detection_pipeline()
    profile_name = f"douyin_{intensity}"

    return pipeline.process_with_profile(input_path, output_path, profile_name)


def analyze_and_recommend(input_path: str) -> Dict:
    """分析视频并推荐最佳处理策略"""
    pipeline = create_anti_detection_pipeline()
    analysis = pipeline.analyze_video_characteristics(input_path)

    return {
        "analysis": analysis,
        "recommended_profile": analysis["recommended_profile"],
        "profile_details": pipeline.processing_profiles[analysis["recommended_profile"]],
        "all_profiles": pipeline.get_profile_comparison()
    }