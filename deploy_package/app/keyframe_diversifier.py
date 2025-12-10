"""
关键帧多样化器 - Keyframe Diversifier

专门针对基于关键帧特征的视频识别，通过视觉特征变换、
几何操作和颜色空间调制来增强关键帧的多样性。
"""

import random
import math
import numpy as np
from typing import List, Dict, Tuple, Optional


class KeyframeDiversifier:
    """关键帧多样化器"""

    def __init__(self, seed: int = None):
        """初始化关键帧多样化器

        Args:
            seed: 随机种子
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # 视觉特征参数
        self.visual_features = {
            "color_space": {
                "hue_shift": (-10, 10),         # 色调偏移(度)
                "saturation": (0.95, 1.05),    # 饱和度调整
                "brightness": (-0.02, 0.02),   # 亮度偏移
                "contrast": (0.98, 1.02),      # 对比度调整
                "gamma": (0.95, 1.05),         # 伽马校正
                "white_balance": (5500, 6500)  # 白平衡(K)
            },
            "spatial": {
                "crop_margin": (0, 2),          # 裁剪边距(像素)
                "scale_factor": (0.999, 1.001), # 缩放因子
                "rotation": (-0.5, 0.5),        # 旋转角度(度)
                "shear": (-0.001, 0.001),       # 剪切变换
                "perspective": (-0.0005, 0.0005) # 透视变换
            },
            "frequency": {
                "sharpen": (-0.1, 0.3),         # 锐化强度
                "blur": (0.0, 0.5),             # 模糊强度
                "noise": (0.0, 0.005),          # 噪声强度
                "edge_enhance": (0.0, 0.2),     # 边缘增强
            },
            "texture": {
                "grain_size": (0.0, 2.0),       # 颗粒大小
                "grain_intensity": (0.0, 0.01), # 颗粒强度
                "dithering": (0.0, 0.5),        # 抖动强度
                "compression_artifact": (0.0, 0.02) # 压缩伪影
            }
        }

    def generate_color_space_transformation(self, intensity: str = "medium") -> List[str]:
        """生成颜色空间变换

        Args:
            intensity: 变换强度

        Returns:
            视频滤镜列表
        """
        filters = []
        color_params = self.visual_features["color_space"]

        # 强度映射
        intensity_factors = {
            "subtle": 0.3,
            "medium": 0.7,
            "strong": 1.0,
            "extreme": 1.5
        }

        factor = intensity_factors.get(intensity, 0.7)

        # 色调偏移
        hue_shift = random.uniform(*color_params["hue_shift"]) * factor
        if abs(hue_shift) > 1:
            filters.append(f"hue=h={hue_shift}")

        # 饱和度调整
        saturation = random.uniform(*color_params["saturation"])
        saturation = 1 + (saturation - 1) * factor
        if abs(saturation - 1) > 0.01:
            filters.append(f"hue=s={saturation}")

        # 亮度和对比度
        brightness = random.uniform(*color_params["brightness"]) * factor
        contrast = random.uniform(*color_params["contrast"])
        contrast = 1 + (contrast - 1) * factor

        if abs(brightness) > 0.005 or abs(contrast - 1) > 0.005:
            filters.append(f"eq=brightness={brightness}:contrast={contrast}")

        # 伽马校正
        if intensity in ["strong", "extreme"]:
            gamma = random.uniform(*color_params["gamma"])
            gamma = 1 + (gamma - 1) * factor
            if abs(gamma - 1) > 0.01:
                filters.append(f"eq=gamma={gamma}")

        # 白平衡调整
        if intensity == "extreme":
            wb_temp = random.randint(*color_params["white_balance"])
            # 通过RGB调整模拟白平衡变化
            if wb_temp < 6000:  # 偏暖
                filters.append("eq=gamma_r=1.05:gamma_b=0.95")
            elif wb_temp > 6200:  # 偏冷
                filters.append("eq=gamma_r=0.95:gamma_b=1.05")

        return filters

    def generate_geometric_transformation(self, width: int, height: int,
                                        intensity: str = "medium") -> List[str]:
        """生成几何变换

        Args:
            width: 视频宽度
            height: 视频高度
            intensity: 变换强度

        Returns:
            视频滤镜列表
        """
        filters = []
        spatial_params = self.visual_features["spatial"]

        # 裁剪操作
        crop_margin = random.randint(*spatial_params["crop_margin"])
        if crop_margin > 0:
            new_width = width - 2 * crop_margin
            new_height = height - 2 * crop_margin
            filters.append(f"crop={new_width}:{new_height}:{crop_margin}:{crop_margin}")
            # 恢复原始尺寸
            filters.append(f"scale={width}:{height}")

        # 微小缩放
        if intensity in ["medium", "strong", "extreme"]:
            scale_factor = random.uniform(*spatial_params["scale_factor"])
            if abs(scale_factor - 1) > 0.0005:
                temp_width = int(width * scale_factor)
                temp_height = int(height * scale_factor)
                filters.append(f"scale={temp_width}:{temp_height}")
                filters.append(f"scale={width}:{height}")

        # 微旋转
        if intensity in ["strong", "extreme"]:
            rotation = random.uniform(*spatial_params["rotation"])
            if abs(rotation) > 0.1:
                # 旋转角度转换为弧度
                angle_rad = math.radians(rotation)
                filters.append(f"rotate=angle={angle_rad}:fillcolor=black:bilinear=0")

        # 透视变换
        if intensity == "extreme":
            persp = random.uniform(*spatial_params["perspective"])
            if abs(persp) > 0.0002:
                # 简单的透视变换
                x_offset = int(width * persp)
                y_offset = int(height * persp)
                if x_offset != 0 or y_offset != 0:
                    filters.append(f"perspective=x0=0:y0=0:x1={width}:y1={y_offset}:x2={x_offset}:y2={height}:x3={width}:y3={height}:interpolation=linear")

        return filters

    def generate_frequency_domain_processing(self, intensity: str = "medium") -> List[str]:
        """生成频域处理

        Args:
            intensity: 处理强度

        Returns:
            视频滤镜列表
        """
        filters = []
        freq_params = self.visual_features["frequency"]

        # 锐化/模糊
        processing_type = random.choice(["sharpen", "blur", "none"])

        if processing_type == "sharpen" and intensity in ["medium", "strong", "extreme"]:
            sharpen_amount = random.uniform(*freq_params["sharpen"])
            if sharpen_amount > 0.05:
                filters.append(f"unsharp=luma_msize_x=3:luma_msize_y=3:luma_amount={sharpen_amount}")

        elif processing_type == "blur" and intensity in ["medium", "strong", "extreme"]:
            blur_amount = random.uniform(*freq_params["blur"])
            if blur_amount > 0.1:
                filters.append(f"boxblur=luma_radius={blur_amount}")

        # 边缘增强 - 使用 unsharp 替代复杂的 blend
        if intensity in ["strong", "extreme"]:
            edge_enhance = random.uniform(*freq_params["edge_enhance"])
            if edge_enhance > 0.05:
                # 使用 unsharp 滤镜进行边缘增强，避免多输入滤镜
                filters.append(f"unsharp=luma_msize_x=3:luma_msize_y=3:luma_amount={edge_enhance*2}")

        return filters

    def generate_texture_modification(self, intensity: str = "medium") -> List[str]:
        """生成纹理修改

        Args:
            intensity: 修改强度

        Returns:
            视频滤镜列表
        """
        filters = []
        texture_params = self.visual_features["texture"]

        # 颗粒噪声
        if intensity in ["medium", "strong", "extreme"]:
            grain_intensity = random.uniform(*texture_params["grain_intensity"])
            if grain_intensity > 0.002:
                noise_seed = random.randint(1, 10000)
                filters.append(f"noise=alls={int(grain_intensity*1000)}:allf=t+u")

        # 抖动处理
        if intensity in ["strong", "extreme"]:
            dithering = random.uniform(*texture_params["dithering"])
            if dithering > 0.1:
                # 通过色彩量化模拟抖动
                colors = max(128, int(256 - dithering * 128))
                filters.append(f"palettegen=max_colors={colors}")

        # 压缩伪影模拟
        if intensity == "extreme":
            compression = random.uniform(*texture_params["compression_artifact"])
            if compression > 0.005:
                # 通过轻微的色彩带化模拟压缩伪影
                filters.append(f"posterize=nb_bits={max(6, int(8 - compression * 100))}")

        return filters

    def generate_histogram_modification(self, intensity: str = "medium") -> List[str]:
        """生成直方图修改

        Args:
            intensity: 修改强度

        Returns:
            视频滤镜列表
        """
        filters = []

        if intensity in ["medium", "strong", "extreme"]:
            # 直方图均衡化变体
            modification_type = random.choice(["stretch", "equalize", "adaptive"])

            if modification_type == "stretch":
                # 对比度拉伸
                stretch_factor = random.uniform(0.98, 1.02)
                filters.append(f"eq=contrast={stretch_factor}")

            elif modification_type == "equalize":
                # 局部直方图均衡化
                if intensity in ["strong", "extreme"]:
                    filters.append("histeq=strength=0.2:intensity=0.21")

            elif modification_type == "adaptive" and intensity == "extreme":
                # 自适应直方图均衡化
                filters.append("eq=eval=frame")

        return filters

    def generate_keyframe_pattern_disruption(self, fps: float, duration: float) -> List[str]:
        """生成关键帧模式干扰

        Args:
            fps: 帧率
            duration: 时长

        Returns:
            编码参数列表
        """
        params = []

        # 关键帧间隔随机化
        base_interval = int(fps * 2)  # 基础2秒间隔
        min_interval = max(1, int(fps * 0.5))
        max_interval = int(fps * 5)

        # 生成不规律的关键帧模式
        keyframe_intervals = []
        current_time = 0
        while current_time < duration:
            interval = random.randint(min_interval, max_interval)
            keyframe_intervals.append(interval)
            current_time += interval / fps

        # 构建强制关键帧表达式
        if len(keyframe_intervals) > 1:
            force_keyframes = []
            time_acc = 0
            for interval in keyframe_intervals[:-1]:
                time_acc += interval / fps
                force_keyframes.append(f"{time_acc:.2f}")

            if force_keyframes:
                params.append(f"force_key_frames=expr:gte(t,n_forced*{random.uniform(1.5, 4.0)})")

        return params

    def apply_keyframe_diversification(self, video_info: Dict,
                                     strategy: str = "comprehensive") -> Dict:
        """应用关键帧多样化

        Args:
            video_info: 视频信息
            strategy: 多样化策略

        Returns:
            完整的多样化配置
        """
        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))
        fps = float(video_info.get("fps", 25))
        duration = float(video_info.get("duration", 60))

        # 策略映射
        strategy_intensities = {
            "minimal": "subtle",
            "balanced": "medium",
            "comprehensive": "strong",
            "maximum": "extreme"
        }

        intensity = strategy_intensities.get(strategy, "medium")

        # 生成各种变换
        color_filters = self.generate_color_space_transformation(intensity)
        geometric_filters = self.generate_geometric_transformation(width, height, intensity)
        frequency_filters = self.generate_frequency_domain_processing(intensity)
        texture_filters = self.generate_texture_modification(intensity)
        histogram_filters = self.generate_histogram_modification(intensity)
        keyframe_params = self.generate_keyframe_pattern_disruption(fps, duration)

        # 组合所有视频滤镜
        all_video_filters = []
        all_video_filters.extend(color_filters)
        all_video_filters.extend(geometric_filters)
        all_video_filters.extend(frequency_filters)
        all_video_filters.extend(texture_filters)
        all_video_filters.extend(histogram_filters)

        # 随机化滤镜顺序
        if len(all_video_filters) > 1:
            random.shuffle(all_video_filters)

        return {
            "video_filters": all_video_filters,
            "keyframe_params": keyframe_params,
            "diversification_score": self._calculate_diversification_score(all_video_filters),
            "strategy": strategy,
            "intensity": intensity,
            "feature_modifications": {
                "color_space": len(color_filters),
                "geometric": len(geometric_filters),
                "frequency": len(frequency_filters),
                "texture": len(texture_filters),
                "histogram": len(histogram_filters)
            }
        }

    def _calculate_diversification_score(self, filters: List[str]) -> float:
        """计算多样化评分"""
        score = 0.0
        feature_weights = {
            "hue": 0.15, "eq": 0.12, "crop": 0.10, "scale": 0.08,
            "rotate": 0.20, "unsharp": 0.10, "blur": 0.10,
            "noise": 0.15, "histeq": 0.18, "perspective": 0.25
        }

        for filter_str in filters:
            for feature, weight in feature_weights.items():
                if feature in filter_str:
                    score += weight

        return min(1.0, score)

    def calculate_keyframe_complexity(self, config: Dict) -> Dict:
        """计算关键帧复杂度分析"""
        video_filters = config["video_filters"]
        keyframe_params = config["keyframe_params"]

        complexity_analysis = {
            "visual_complexity": self._calculate_diversification_score(video_filters),
            "temporal_complexity": len(keyframe_params) * 0.3,
            "feature_coverage": len([v for v in config["feature_modifications"].values() if v > 0]),
            "overall_complexity": 0.0
        }

        # 计算综合复杂度
        complexity_analysis["overall_complexity"] = (
            complexity_analysis["visual_complexity"] * 0.6 +
            complexity_analysis["temporal_complexity"] * 0.3 +
            (complexity_analysis["feature_coverage"] / 5) * 0.1
        )

        return complexity_analysis

    def generate_diversification_report(self, config: Dict) -> Dict:
        """生成多样化报告"""
        complexity = self.calculate_keyframe_complexity(config)

        return {
            "strategy": config["strategy"],
            "total_filters": len(config["video_filters"]),
            "complexity_analysis": complexity,
            "modified_features": [
                "色彩空间特征", "几何空间特征", "频域特征",
                "纹理特征", "直方图分布", "关键帧模式"
            ],
            "diversification_techniques": [
                "颜色空间变换", "微几何变形", "频域处理",
                "纹理修改", "直方图调整", "关键帧模式扰动"
            ],
            "estimated_effectiveness": {
                "feature_point_detection": "高抗性" if complexity["overall_complexity"] > 0.7 else "中等抗性",
                "histogram_matching": "高抗性" if config["feature_modifications"]["histogram"] > 0 else "低抗性",
                "texture_analysis": "高抗性" if config["feature_modifications"]["texture"] > 1 else "中等抗性",
                "geometric_matching": "高抗性" if config["feature_modifications"]["geometric"] > 1 else "低抗性"
            }
        }


def create_keyframe_diversifier(randomize: bool = True) -> KeyframeDiversifier:
    """创建关键帧多样化器实例"""
    seed = None if randomize else 42
    return KeyframeDiversifier(seed)


def keyframe_diversification_benchmark(video_info: Dict) -> Dict:
    """关键帧多样化基准测试"""
    diversifier = create_keyframe_diversifier()
    strategies = ["minimal", "balanced", "comprehensive", "maximum"]

    results = {}
    for strategy in strategies:
        config = diversifier.apply_keyframe_diversification(video_info, strategy)
        report = diversifier.generate_diversification_report(config)

        results[strategy] = {
            "configuration": config,
            "analysis": report,
            "recommendation": {
                "minimal": "保持视觉质量，适用于质量敏感场景",
                "balanced": "平衡效果和质量，适用于大多数场景",
                "comprehensive": "强化多样化，适用于严格检测环境",
                "maximum": "最大程度多样化，适用于极高风险场景"
            }[strategy]
        }

    return results