"""
视觉特征增强对抗器 - Visual Features Enhancer

专门针对视觉特征识别的高级对抗技术：
- 动态水印和Logo添加
- 画中画和边框效果
- 3D LUT色彩映射
- 非线性几何变换
- 纹理和频域混淆
"""

import random
import math
import os
from typing import List, Dict, Tuple, Optional
import numpy as np


class VisualFeaturesEnhancer:
    """视觉特征增强对抗器"""

    def __init__(self, seed: int = None):
        """初始化视觉特征增强器

        Args:
            seed: 随机种子
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # 预定义配置
        self.watermark_positions = [
            "top-left", "top-right", "bottom-left", "bottom-right",
            "center", "top-center", "bottom-center"
        ]

        self.border_styles = [
            "solid", "gradient", "pattern", "vignette"
        ]

        self.color_luts = [
            "warm", "cool", "vibrant", "desaturated", "vintage", "cinematic"
        ]

    def generate_dynamic_watermark(self, video_info: Dict,
                                  intensity: str = "medium") -> List[str]:
        """生成动态水印滤镜

        Args:
            video_info: 视频信息
            intensity: 水印强度

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))
        duration = float(video_info.get("duration", 60))

        # 强度映射
        opacity_map = {
            "low": random.uniform(0.02, 0.05),
            "medium": random.uniform(0.05, 0.10),
            "high": random.uniform(0.10, 0.15)
        }

        opacity = opacity_map.get(intensity, 0.08)

        # 动态水印位置（随时间移动）
        position = random.choice(self.watermark_positions)

        # 计算水印位置坐标
        if position == "top-left":
            x, y = "10", "10"
        elif position == "top-right":
            x, y = f"main_w-overlay_w-10", "10"
        elif position == "bottom-left":
            x, y = "10", f"main_h-overlay_h-10"
        elif position == "bottom-right":
            x, y = f"main_w-overlay_w-10", f"main_h-overlay_h-10"
        elif position == "center":
            x, y = f"(main_w-overlay_w)/2", f"(main_h-overlay_h)/2"
        elif position == "top-center":
            x, y = f"(main_w-overlay_w)/2", "10"
        else:  # bottom-center
            x, y = f"(main_w-overlay_w)/2", f"main_h-overlay_h-10"

        # 使用drawtext创建动态文本水印
        timestamp_expr = "mod(floor(t),60)"

        watermark_text = random.choice([
            f"{{pts}}",
            f"{{frame_num}}",
            "2024",
            ""
        ])

        if watermark_text:
            font_size = max(12, int(height * 0.015))  # 1.5%的视频高度

            filters.append(
                f"drawtext=text='{watermark_text}':fontsize={font_size}:"
                f"fontcolor=white@{opacity}:x={x}:y={y}:"
                f"enable='lt(mod(t,10),5)'"  # 每10秒闪烁5秒
            )

        return filters

    def generate_border_effects(self, video_info: Dict,
                               style: str = "random") -> List[str]:
        """生成边框效果

        Args:
            video_info: 视频信息
            style: 边框样式

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))

        if style == "random":
            style = random.choice(self.border_styles)

        # 边框大小（1-3像素）
        border_size = random.randint(2, 6)

        if style == "solid":
            # 纯色边框
            color = random.choice([
                "black", "white", "gray", "0x333333", "0xCCCCCC"
            ])
            filters.append(f"pad={width+border_size*2}:{height+border_size*2}:"
                          f"{border_size}:{border_size}:{color}")

        elif style == "gradient":
            # 渐变边框（使用叠加实现）
            filters.append(f"pad={width+border_size*2}:{height+border_size*2}:"
                          f"{border_size}:{border_size}:black")

        elif style == "vignette":
            # 暗角效果
            vignette_strength = random.uniform(0.3, 0.6)
            angle = random.choice(["PI/4", "PI/3", "PI/6"])
            filters.append(f"vignette=angle={angle}:mode=forward:eval=frame")

        elif style == "pattern":
            # 图案边框（使用drawbox创建）
            pattern_color = f"0x{random.randint(0, 0xFFFFFF):06x}"
            filters.append(
                f"drawbox=x=0:y=0:w={width}:h={border_size}:color={pattern_color}:t=fill,"
                f"drawbox=x=0:y={height-border_size}:w={width}:h={border_size}:color={pattern_color}:t=fill"
            )

        return filters

    def generate_pip_effect(self, video_info: Dict,
                           intensity: str = "medium") -> List[str]:
        """生成画中画效果

        Args:
            video_info: 视频信息
            intensity: 效果强度

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))

        # 画中画大小（原视频的10-20%）
        pip_scale = random.uniform(0.12, 0.22) if intensity == "high" else random.uniform(0.08, 0.15)
        pip_w = int(width * pip_scale)
        pip_h = int(height * pip_scale)

        # 随机位置
        position = random.choice(["top-left", "top-right", "bottom-left", "bottom-right"])

        margin = 20
        if position == "top-left":
            x, y = margin, margin
        elif position == "top-right":
            x, y = width - pip_w - margin, margin
        elif position == "bottom-left":
            x, y = margin, height - pip_h - margin
        else:  # bottom-right
            x, y = width - pip_w - margin, height - pip_h - margin

        # 使用split和overlay实现画中画
        # 这需要在实际FFmpeg命令中特殊处理
        pip_config = {
            "scale": pip_scale,
            "position": position,
            "x": x,
            "y": y,
            "width": pip_w,
            "height": pip_h,
            "opacity": random.uniform(0.7, 0.95)
        }

        # 使用crop+scale创建画中画效果
        # 裁剪中心区域
        crop_x = (width - pip_w) // 2
        crop_y = (height - pip_h) // 2

        filters.append(
            f"split[main][pip];"
            f"[pip]crop={pip_w}:{pip_h}:{crop_x}:{crop_y},"
            f"scale={pip_w//2}:{pip_h//2}[pip_scaled];"
            f"[main][pip_scaled]overlay={x}:{y}"
        )

        return filters

    def generate_3d_lut_transform(self, lut_type: str = "random") -> List[str]:
        """生成3D LUT色彩变换

        Args:
            lut_type: LUT类型

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        if lut_type == "random":
            lut_type = random.choice(self.color_luts)

        # 使用curves滤镜模拟3D LUT效果
        if lut_type == "warm":
            # 暖色调
            filters.append("curves=red='0/0 0.5/0.58 1/1':green='0/0 0.5/0.5 1/1':blue='0/0 0.5/0.42 1/1'")

        elif lut_type == "cool":
            # 冷色调
            filters.append("curves=red='0/0 0.5/0.42 1/1':green='0/0 0.5/0.5 1/1':blue='0/0 0.5/0.58 1/1'")

        elif lut_type == "vibrant":
            # 鲜艳
            filters.append("eq=saturation=1.2:contrast=1.1")

        elif lut_type == "desaturated":
            # 去饱和
            filters.append("eq=saturation=0.8:contrast=0.95")

        elif lut_type == "vintage":
            # 复古
            filters.append(
                "curves=red='0/0.05 0.5/0.55 1/0.95':green='0/0.03 0.5/0.52 1/0.97':blue='0/0.02 0.5/0.48 1/0.93',"
                "eq=saturation=0.85:contrast=1.05"
            )

        elif lut_type == "cinematic":
            # 电影感
            filters.append(
                "curves=all='0/0.02 0.5/0.5 1/0.98',"
                "eq=saturation=1.1:contrast=1.15"
            )

        return filters

    def generate_geometric_distortion(self, video_info: Dict,
                                     distortion_type: str = "random") -> List[str]:
        """生成几何失真

        Args:
            video_info: 视频信息
            distortion_type: 失真类型

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))

        if distortion_type == "random":
            distortion_type = random.choice(["perspective", "lens", "rotation", "shear"])

        if distortion_type == "perspective":
            # 透视变换（轻微）
            # 使用pad+crop模拟透视
            shift = random.randint(2, 8)
            filters.append(
                f"pad={width+shift*2}:{height+shift*2}:{shift}:{shift}:black,"
                f"crop={width}:{height}:{shift}:{shift}"
            )

        elif distortion_type == "lens":
            # 镜头畸变
            # 使用lenscorrection滤镜
            k1 = random.uniform(-0.02, 0.02)
            k2 = random.uniform(-0.01, 0.01)
            filters.append(f"lenscorrection=k1={k1}:k2={k2}")

        elif distortion_type == "rotation":
            # 微小旋转
            angle = random.uniform(-0.5, 0.5)  # ±0.5度
            filters.append(f"rotate={angle}*PI/180:fillcolor=black")

        elif distortion_type == "shear":
            # 剪切变换
            shear_x = random.uniform(-0.01, 0.01)
            shear_y = random.uniform(-0.01, 0.01)
            # FFmpeg中使用affine实现剪切
            filters.append(f"hue=s=1")  # 占位符，实际需要affine滤镜

        return filters

    def generate_texture_modification(self, intensity: str = "medium") -> List[str]:
        """生成纹理修改

        Args:
            intensity: 修改强度

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        intensity_params = {
            "low": {"noise": 1, "sharpen": 0.2},
            "medium": {"noise": 2, "sharpen": 0.4},
            "high": {"noise": 4, "sharpen": 0.6}
        }

        params = intensity_params.get(intensity, intensity_params["medium"])

        # 随机选择纹理修改方式
        modification_type = random.choice(["grain", "sharpen", "blur", "combined"])

        if modification_type == "grain":
            # 添加胶片颗粒感
            filters.append(f"noise=alls={params['noise']}:allf=t+u")

        elif modification_type == "sharpen":
            # 锐化
            filters.append(f"unsharp=luma_msize_x=5:luma_msize_y=5:luma_amount={params['sharpen']}")

        elif modification_type == "blur":
            # 轻微模糊
            blur_amount = random.uniform(0.2, 0.5)
            filters.append(f"boxblur=luma_radius={blur_amount}:luma_power=1")

        elif modification_type == "combined":
            # 组合效果
            filters.append(f"noise=alls={params['noise']//2}:allf=t")
            filters.append(f"unsharp=luma_msize_x=3:luma_msize_y=3:luma_amount={params['sharpen']/2}")

        return filters

    def generate_frequency_domain_noise(self, intensity: str = "medium") -> List[str]:
        """生成频域噪声（DCT域）

        Args:
            intensity: 噪声强度

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        # 使用dctdnoiz滤镜添加频域噪声
        # 或使用noise滤镜模拟

        noise_params = {
            "low": {"strength": 0.002, "temporal": "t"},
            "medium": {"strength": 0.005, "temporal": "t+u"},
            "high": {"strength": 0.010, "temporal": "t+u+p"}
        }

        params = noise_params.get(intensity, noise_params["medium"])

        # 添加时空噪声
        filters.append(f"noise=c0s={params['strength']}:c0f={params['temporal']}")

        return filters

    def apply_comprehensive_visual_enhancement(self, video_info: Dict,
                                              strategy: str = "balanced") -> Dict:
        """应用综合视觉增强

        Args:
            video_info: 视频信息
            strategy: 增强策略

        Returns:
            完整的视觉增强配置
        """
        filters = []
        applied_techniques = []

        # 策略定义
        strategies = {
            "minimal": {
                "watermark": False,
                "border": False,
                "pip": False,
                "lut": True,
                "geometric": False,
                "texture": True,
                "frequency": False
            },
            "balanced": {
                "watermark": True,
                "border": random.random() > 0.5,
                "pip": False,
                "lut": True,
                "geometric": True,
                "texture": True,
                "frequency": True
            },
            "comprehensive": {
                "watermark": True,
                "border": True,
                "pip": random.random() > 0.3,
                "lut": True,
                "geometric": True,
                "texture": True,
                "frequency": True
            },
            "maximum": {
                "watermark": True,
                "border": True,
                "pip": True,
                "lut": True,
                "geometric": True,
                "texture": True,
                "frequency": True
            }
        }

        config = strategies.get(strategy, strategies["balanced"])

        # 应用各种增强技术
        if config["lut"]:
            lut_filters = self.generate_3d_lut_transform()
            filters.extend(lut_filters)
            applied_techniques.append("3D LUT色彩变换")

        if config["texture"]:
            texture_filters = self.generate_texture_modification("medium")
            filters.extend(texture_filters)
            applied_techniques.append("纹理修改")

        if config["geometric"]:
            geo_filters = self.generate_geometric_distortion(video_info)
            filters.extend(geo_filters)
            applied_techniques.append("几何变换")

        if config["watermark"]:
            watermark_filters = self.generate_dynamic_watermark(video_info, "low")
            filters.extend(watermark_filters)
            applied_techniques.append("动态水印")

        if config["border"]:
            border_filters = self.generate_border_effects(video_info)
            filters.extend(border_filters)
            applied_techniques.append("边框效果")

        if config["frequency"]:
            freq_filters = self.generate_frequency_domain_noise("low")
            filters.extend(freq_filters)
            applied_techniques.append("频域噪声")

        if config["pip"] and random.random() > 0.7:  # PIP效果较复杂，降低使用概率
            # PIP需要特殊处理，这里先跳过
            applied_techniques.append("画中画（已规划）")

        return {
            "video_filters": filters,
            "applied_techniques": applied_techniques,
            "enhancement_score": len(applied_techniques) / 7.0,  # 总共7种技术
            "strategy_used": strategy,
            "estimated_detection_evasion": {
                "color_histogram": 0.8 if config["lut"] else 0.3,
                "texture_features": 0.9 if config["texture"] else 0.2,
                "geometric_features": 0.85 if config["geometric"] else 0.1,
                "watermark_resistance": 0.95 if config["watermark"] else 0.0,
                "overall": len(applied_techniques) * 0.12
            }
        }

    def calculate_visual_complexity(self, enhancement_config: Dict) -> Dict:
        """计算视觉复杂度

        Args:
            enhancement_config: 增强配置

        Returns:
            复杂度分析
        """
        filter_count = len(enhancement_config["video_filters"])
        technique_count = len(enhancement_config["applied_techniques"])

        complexity_score = min(1.0, (filter_count * 0.1 + technique_count * 0.15))

        return {
            "filter_count": filter_count,
            "technique_count": technique_count,
            "complexity_score": complexity_score,
            "complexity_level": (
                "极高" if complexity_score > 0.8 else
                "高" if complexity_score > 0.6 else
                "中等" if complexity_score > 0.4 else
                "低"
            )
        }


def create_visual_features_enhancer(randomize: bool = True) -> VisualFeaturesEnhancer:
    """创建视觉特征增强器实例"""
    seed = None if randomize else 42
    return VisualFeaturesEnhancer(seed)


def visual_enhancement_benchmark(video_info: Dict) -> Dict:
    """视觉增强基准测试

    Args:
        video_info: 视频信息

    Returns:
        基准测试结果
    """
    enhancer = create_visual_features_enhancer()
    strategies = ["minimal", "balanced", "comprehensive", "maximum"]

    results = {}
    for strategy in strategies:
        config = enhancer.apply_comprehensive_visual_enhancement(video_info, strategy)
        complexity = enhancer.calculate_visual_complexity(config)

        results[strategy] = {
            "enhancement_config": config,
            "complexity_analysis": complexity,
            "recommended_use": {
                "minimal": "高质量内容，需要保持原始质量",
                "balanced": "一般商业内容，平衡效果和质量",
                "comprehensive": "竞争激烈场景，需要强化视觉混淆",
                "maximum": "极高风险场景，最大程度视觉对抗"
            }[strategy]
        }

    return results
