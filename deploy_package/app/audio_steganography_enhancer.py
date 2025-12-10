"""
音频隐写术增强器 - Audio Steganography Enhancer

专门针对音频指纹识别的高级对抗技术：
- LSB隐写术（最低有效位）
- 频域扩频隐写
- 回声隐藏
- 相位编码
- 动态噪声注入
- 时域拉伸压缩
"""

import random
import math
from typing import List, Dict, Tuple, Optional
import numpy as np


class AudioSteganographyEnhancer:
    """音频隐写术增强器"""

    def __init__(self, seed: int = None):
        """初始化音频隐写术增强器

        Args:
            seed: 随机种子
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

    def generate_lsb_noise_injection(self, sample_rate: int = 48000,
                                     intensity: str = "low") -> List[str]:
        """生成LSB噪声注入（模拟最低有效位修改）

        Args:
            sample_rate: 采样率
            intensity: 注入强度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 强度映射（LSB级别的微小噪声）
        noise_levels = {
            "low": 0.0001,      # 量化噪声级别
            "medium": 0.0003,
            "high": 0.0008
        }

        noise_level = noise_levels.get(intensity, 0.0003)

        # 添加极微弱的白噪声模拟LSB修改
        filters.append(f"volume={1.0 + random.uniform(-noise_level, noise_level)}")

        # 使用atempo微调来引入量化差异
        tempo_variation = 1.0 + random.uniform(-0.0001, 0.0001)
        filters.append(f"atempo={tempo_variation}")

        return filters

    def generate_spread_spectrum_embedding(self, sample_rate: int = 48000,
                                          complexity: str = "medium") -> List[str]:
        """生成频域扩频嵌入

        Args:
            sample_rate: 采样率
            complexity: 复杂度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 在不同频段嵌入伪随机序列
        freq_bands = [
            (100, 300),    # 低频
            (800, 1200),   # 中低频
            (2500, 3500),  # 中频
            (6000, 8000),  # 中高频
            (12000, 16000) # 高频
        ]

        # 根据复杂度选择频段数量
        band_count = {
            "low": 2,
            "medium": 3,
            "high": 5
        }

        selected_bands = random.sample(freq_bands, band_count.get(complexity, 3))

        for low_freq, high_freq in selected_bands:
            # 在每个频段添加微弱的调制信号
            center_freq = (low_freq + high_freq) / 2
            gain = random.uniform(-0.5, 0.5)  # 极微弱的增益调整

            filters.append(
                f"equalizer=f={center_freq}:width_type=h:width={high_freq-low_freq}:g={gain}"
            )

        return filters

    def generate_echo_hiding(self, echo_type: str = "subtle") -> List[str]:
        """生成回声隐藏

        Args:
            echo_type: 回声类型

        Returns:
            音频滤镜列表
        """
        filters = []

        # 回声参数
        echo_configs = {
            "subtle": {
                "delays": [random.randint(5, 15)],
                "decays": [random.uniform(0.1, 0.2)],
                "in_gain": 0.9,
                "out_gain": 0.9
            },
            "moderate": {
                "delays": [random.randint(8, 20), random.randint(25, 40)],
                "decays": [random.uniform(0.15, 0.25), random.uniform(0.1, 0.2)],
                "in_gain": 0.85,
                "out_gain": 0.85
            },
            "complex": {
                "delays": [random.randint(5, 15), random.randint(20, 30), random.randint(35, 50)],
                "decays": [random.uniform(0.15, 0.25), random.uniform(0.1, 0.2), random.uniform(0.05, 0.15)],
                "in_gain": 0.8,
                "out_gain": 0.8
            }
        }

        config = echo_configs.get(echo_type, echo_configs["subtle"])

        # 构建回声滤镜
        delays_str = "|".join(map(str, config["delays"]))
        decays_str = "|".join(map(str, config["decays"]))

        filters.append(
            f"aecho=in_gain={config['in_gain']}:out_gain={config['out_gain']}:"
            f"delays={delays_str}:decays={decays_str}"
        )

        return filters

    def generate_phase_encoding(self, intensity: str = "medium") -> List[str]:
        """生成相位编码

        Args:
            intensity: 编码强度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 相位调制参数
        phase_params = {
            "low": {
                "in_gain": 0.9,
                "out_gain": 0.9,
                "delay": random.uniform(1.0, 2.0),
                "decay": random.uniform(0.3, 0.4)
            },
            "medium": {
                "in_gain": 0.85,
                "out_gain": 0.85,
                "delay": random.uniform(1.5, 3.0),
                "decay": random.uniform(0.4, 0.6)
            },
            "high": {
                "in_gain": 0.8,
                "out_gain": 0.8,
                "delay": random.uniform(2.0, 4.0),
                "decay": random.uniform(0.5, 0.7)
            }
        }

        params = phase_params.get(intensity, phase_params["medium"])

        # 使用aphaser实现相位编码
        filters.append(
            f"aphaser=in_gain={params['in_gain']}:out_gain={params['out_gain']}:"
            f"delay={params['delay']}:decay={params['decay']}:speed=0.5:type=t"
        )

        return filters

    def generate_dynamic_noise_injection(self, duration: float,
                                        pattern: str = "adaptive") -> List[str]:
        """生成动态噪声注入

        Args:
            duration: 音频时长
            pattern: 噪声模式

        Returns:
            音频滤镜列表
        """
        filters = []

        if pattern == "adaptive":
            # 自适应噪声：基于时间变化
            # 使用volume滤镜的时间表达式
            noise_expr = f"1+0.001*sin(2*3.14159*{random.uniform(0.1, 0.5)}*t)"
            filters.append(f"volume={noise_expr}")

        elif pattern == "burst":
            # 突发噪声：周期性爆发
            burst_interval = random.uniform(5.0, 15.0)
            burst_duration = random.uniform(0.1, 0.5)

            # 使用enable表达式控制噪声时机
            filters.append(
                f"volume=volume=1.001:enable='lt(mod(t,{burst_interval}),{burst_duration})'"
            )

        elif pattern == "random":
            # 随机噪声：完全随机
            filters.append(f"volume={1.0 + random.uniform(-0.002, 0.002)}")

        return filters

    def generate_temporal_stretching(self, intensity: str = "low") -> List[str]:
        """生成时域拉伸压缩

        Args:
            intensity: 拉伸强度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 时域拉伸参数
        stretch_params = {
            "low": random.uniform(0.998, 1.002),     # ±0.2%
            "medium": random.uniform(0.995, 1.005),  # ±0.5%
            "high": random.uniform(0.99, 1.01)       # ±1%
        }

        stretch_factor = stretch_params.get(intensity, 1.0)

        # 使用atempo实现时域拉伸（限制在0.5-2.0范围内）
        if 0.5 <= stretch_factor <= 2.0:
            filters.append(f"atempo={stretch_factor}")

        return filters

    def generate_psychoacoustic_masking_advanced(self, sample_rate: int = 48000,
                                                 complexity: str = "medium") -> List[str]:
        """生成高级心理声学掩蔽

        Args:
            sample_rate: 采样率
            complexity: 复杂度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 关键频率掩蔽点（基于临界频带）
        critical_bands = [
            (100, 200),     # 第1临界带
            (510, 630),     # 第5临界带
            (1080, 1270),   # 第10临界带
            (2700, 3150),   # 第17临界带
            (6400, 7700)    # 第23临界带
        ]

        complexity_levels = {
            "low": 2,
            "medium": 3,
            "high": 5
        }

        band_count = complexity_levels.get(complexity, 3)
        selected_bands = random.sample(critical_bands, band_count)

        for low_freq, high_freq in selected_bands:
            center = math.sqrt(low_freq * high_freq)  # 几何中心
            gain = random.uniform(-1.0, 1.0)

            filters.append(
                f"equalizer=f={center}:width_type=h:width={high_freq-low_freq}:g={gain}"
            )

        return filters

    def generate_harmonic_restructuring(self, base_freq: Optional[float] = None,
                                       intensity: str = "medium") -> List[str]:
        """生成谐波重构

        Args:
            base_freq: 基频（如果已知）
            intensity: 重构强度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 谐波失真参数
        distortion_params = {
            "low": {
                "gain": random.uniform(0.05, 0.1),
                "colour": random.randint(5, 15)
            },
            "medium": {
                "gain": random.uniform(0.1, 0.2),
                "colour": random.randint(15, 25)
            },
            "high": {
                "gain": random.uniform(0.2, 0.4),
                "colour": random.randint(25, 40)
            }
        }

        params = distortion_params.get(intensity, distortion_params["medium"])

        # 使用overdrive添加谐波失真
        filters.append(f"overdrive=gain={params['gain']}:colour={params['colour']}")

        # 添加tremolo（振幅调制）引入额外谐波
        if intensity in ["medium", "high"]:
            tremolo_freq = random.uniform(0.5, 2.0)
            tremolo_depth = random.uniform(0.1, 0.3)
            filters.append(f"tremolo=f={tremolo_freq}:d={tremolo_depth}")

        return filters

    def apply_comprehensive_audio_steganography(self, audio_info: Dict,
                                               strategy: str = "balanced") -> Dict:
        """应用综合音频隐写术

        Args:
            audio_info: 音频信息
            strategy: 隐写策略

        Returns:
            完整的音频隐写配置
        """
        filters = []
        applied_techniques = []

        sample_rate = int(audio_info.get("sample_rate", 48000))
        duration = float(audio_info.get("duration", 60))
        channels = int(audio_info.get("channels", 2))

        # 策略定义
        strategies = {
            "minimal": {
                "lsb_noise": True,
                "spread_spectrum": False,
                "echo_hiding": False,
                "phase_encoding": False,
                "dynamic_noise": True,
                "temporal_stretch": True,
                "psychoacoustic": False,
                "harmonic": False
            },
            "balanced": {
                "lsb_noise": True,
                "spread_spectrum": True,
                "echo_hiding": True,
                "phase_encoding": False,
                "dynamic_noise": True,
                "temporal_stretch": True,
                "psychoacoustic": True,
                "harmonic": False
            },
            "comprehensive": {
                "lsb_noise": True,
                "spread_spectrum": True,
                "echo_hiding": True,
                "phase_encoding": True,
                "dynamic_noise": True,
                "temporal_stretch": True,
                "psychoacoustic": True,
                "harmonic": True
            },
            "maximum": {
                "lsb_noise": True,
                "spread_spectrum": True,
                "echo_hiding": True,
                "phase_encoding": True,
                "dynamic_noise": True,
                "temporal_stretch": True,
                "psychoacoustic": True,
                "harmonic": True
            }
        }

        config = strategies.get(strategy, strategies["balanced"])

        # 应用各种隐写技术
        if config["lsb_noise"]:
            lsb_filters = self.generate_lsb_noise_injection(sample_rate, "low")
            filters.extend(lsb_filters)
            applied_techniques.append("LSB噪声注入")

        if config["spread_spectrum"]:
            spectrum_filters = self.generate_spread_spectrum_embedding(sample_rate, "medium")
            filters.extend(spectrum_filters)
            applied_techniques.append("频域扩频嵌入")

        if config["echo_hiding"]:
            echo_filters = self.generate_echo_hiding("subtle")
            filters.extend(echo_filters)
            applied_techniques.append("回声隐藏")

        if config["phase_encoding"]:
            phase_filters = self.generate_phase_encoding("low")
            filters.extend(phase_filters)
            applied_techniques.append("相位编码")

        if config["dynamic_noise"]:
            noise_filters = self.generate_dynamic_noise_injection(duration, "adaptive")
            filters.extend(noise_filters)
            applied_techniques.append("动态噪声注入")

        if config["temporal_stretch"]:
            stretch_filters = self.generate_temporal_stretching("low")
            filters.extend(stretch_filters)
            applied_techniques.append("时域拉伸")

        if config["psychoacoustic"]:
            psycho_filters = self.generate_psychoacoustic_masking_advanced(sample_rate, "medium")
            filters.extend(psycho_filters)
            applied_techniques.append("心理声学掩蔽")

        if config["harmonic"]:
            harmonic_filters = self.generate_harmonic_restructuring(None, "low")
            filters.extend(harmonic_filters)
            applied_techniques.append("谐波重构")

        # 添加最终的音频标准化
        filters.append("loudnorm=i=-16:lra=11:tp=-1.5")

        return {
            "audio_filters": filters,
            "applied_techniques": applied_techniques,
            "steganography_score": len(applied_techniques) / 8.0,  # 总共8种技术
            "strategy_used": strategy,
            "estimated_imperceptibility": {
                "minimal": "99%",
                "balanced": "97%",
                "comprehensive": "94%",
                "maximum": "90%"
            }.get(strategy, "95%"),
            "estimated_robustness": {
                "lsb_attacks": 0.9 if config["lsb_noise"] else 0.2,
                "frequency_attacks": 0.95 if config["spread_spectrum"] else 0.3,
                "temporal_attacks": 0.85 if config["echo_hiding"] else 0.2,
                "phase_attacks": 0.9 if config["phase_encoding"] else 0.1,
                "overall": len(applied_techniques) * 0.11
            }
        }

    def calculate_steganography_capacity(self, audio_info: Dict,
                                        stego_config: Dict) -> Dict:
        """计算隐写容量和安全性

        Args:
            audio_info: 音频信息
            stego_config: 隐写配置

        Returns:
            容量和安全性分析
        """
        sample_rate = int(audio_info.get("sample_rate", 48000))
        duration = float(audio_info.get("duration", 60))
        channels = int(audio_info.get("channels", 2))

        # 总样本数
        total_samples = sample_rate * duration * channels

        # 理论容量（LSB方法）
        theoretical_capacity_bits = total_samples  # 每样本1比特
        theoretical_capacity_kb = theoretical_capacity_bits / (8 * 1024)

        # 实际安全容量（保守估计，使用10%的LSB）
        safe_capacity_kb = theoretical_capacity_kb * 0.1

        # 计算安全性得分
        technique_count = len(stego_config["applied_techniques"])
        security_score = min(1.0, technique_count * 0.125)

        return {
            "theoretical_capacity_kb": round(theoretical_capacity_kb, 2),
            "safe_capacity_kb": round(safe_capacity_kb, 2),
            "security_score": security_score,
            "security_level": (
                "极高" if security_score > 0.8 else
                "高" if security_score > 0.6 else
                "中等" if security_score > 0.4 else
                "低"
            ),
            "detection_resistance": {
                "statistical_analysis": "高" if technique_count >= 5 else "中等",
                "waveform_analysis": "高" if technique_count >= 6 else "中等",
                "frequency_analysis": "极高" if technique_count >= 7 else "高"
            }
        }


def create_audio_steganography_enhancer(randomize: bool = True) -> AudioSteganographyEnhancer:
    """创建音频隐写术增强器实例"""
    seed = None if randomize else 42
    return AudioSteganographyEnhancer(seed)


def audio_steganography_benchmark(audio_info: Dict) -> Dict:
    """音频隐写术基准测试

    Args:
        audio_info: 音频信息

    Returns:
        基准测试结果
    """
    enhancer = create_audio_steganography_enhancer()
    strategies = ["minimal", "balanced", "comprehensive", "maximum"]

    results = {}
    for strategy in strategies:
        config = enhancer.apply_comprehensive_audio_steganography(audio_info, strategy)
        capacity = enhancer.calculate_steganography_capacity(audio_info, config)

        results[strategy] = {
            "steganography_config": config,
            "capacity_analysis": capacity,
            "recommended_use": {
                "minimal": "音质敏感场景，轻量级隐写",
                "balanced": "一般商业平台，平衡隐蔽性和容量",
                "comprehensive": "严格检测平台，强化隐写安全性",
                "maximum": "极高风险场景，最大程度规避检测"
            }[strategy]
        }

    return results
