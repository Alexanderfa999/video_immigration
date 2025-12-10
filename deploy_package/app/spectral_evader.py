"""
频谱分析逃避器 - Spectral Analysis Evader

专门对抗基于频谱分析的音视频指纹识别技术，
通过频域变换、谐波调制和声学特征混淆来规避检测。
"""

import random
import math
import numpy as np
from typing import List, Dict, Tuple, Optional


class SpectralEvader:
    """频谱分析逃避器"""

    def __init__(self, seed: int = None):
        """初始化频谱逃避器

        Args:
            seed: 随机种子
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # 频谱处理参数
        self.freq_bands = {
            "sub_bass": (20, 60),      # 次低音
            "bass": (60, 250),         # 低音
            "low_mid": (250, 500),     # 中低音
            "mid": (500, 2000),        # 中音
            "high_mid": (2000, 4000),  # 中高音
            "presence": (4000, 6000),  # 临场感
            "brilliance": (6000, 20000) # 高音
        }

    def generate_frequency_domain_noise(self, sample_rate: int = 44100,
                                      intensity: str = "medium") -> List[str]:
        """生成频域噪声

        Args:
            sample_rate: 音频采样率
            intensity: 噪声强度

        Returns:
            音频滤镜列表
        """
        filters = []

        # 强度参数
        noise_levels = {
            "low": 0.001,
            "medium": 0.003,
            "high": 0.008
        }

        base_noise = noise_levels.get(intensity, noise_levels["medium"])

        # 多频段白噪声
        for band_name, (low_freq, high_freq) in self.freq_bands.items():
            if random.random() < 0.3:  # 30%概率为该频段添加噪声
                noise_level = base_noise * random.uniform(0.5, 2.0)
                center_freq = math.sqrt(low_freq * high_freq)  # 几何中心
                bandwidth = (high_freq - low_freq) * 0.3

                # 添加带限噪声
                filters.append(
                    f"highpass=f={low_freq}:poles=2"
                )
                filters.append(
                    f"lowpass=f={high_freq}:poles=2"
                )
                filters.append(
                    f"volume={noise_level}"
                )

        return filters

    def generate_harmonic_distortion(self, intensity: str = "medium") -> List[str]:
        """生成谐波失真

        Args:
            intensity: 失真强度

        Returns:
            音频滤镜列表
        """
        filters = []

        distortion_levels = {
            "low": {"gain": 0.1, "overdrive": 5},
            "medium": {"gain": 0.3, "overdrive": 15},
            "high": {"gain": 0.6, "overdrive": 30}
        }

        params = distortion_levels.get(intensity, distortion_levels["medium"])

        # 软限幅失真
        gain = params["gain"] * random.uniform(0.5, 1.5)
        filters.append(f"overdrive=gain={gain}:colour={params['overdrive']}")

        # 磁带饱和模拟
        if intensity in ["medium", "high"]:
            saturation = random.uniform(0.1, 0.3)
            filters.append(f"compand=attacks=0.1:decays=0.2:points=-80/-80|-10/{-10*(1-saturation)}|0/0")

        return filters

    def generate_spectral_tilt(self, tilt_direction: str = "random") -> List[str]:
        """生成频谱倾斜

        Args:
            tilt_direction: 倾斜方向 (high/low/random)

        Returns:
            音频滤镜列表
        """
        filters = []

        if tilt_direction == "random":
            tilt_direction = random.choice(["high", "low"])

        # 计算倾斜参数
        tilt_amount = random.uniform(1, 3)  # dB

        if tilt_direction == "high":
            # 高频增强
            filters.append(f"treble=gain={tilt_amount}:frequency={random.randint(8000, 12000)}")
            filters.append(f"bass=gain={-tilt_amount*0.5}:frequency={random.randint(100, 200)}")
        else:
            # 低频增强
            filters.append(f"bass=gain={tilt_amount}:frequency={random.randint(100, 200)}")
            filters.append(f"treble=gain={-tilt_amount*0.5}:frequency={random.randint(8000, 12000)}")

        return filters

    def generate_phase_modulation(self, modulation_type: str = "subtle") -> List[str]:
        """生成相位调制

        Args:
            modulation_type: 调制类型 (subtle/complex)

        Returns:
            音频滤镜列表
        """
        filters = []

        if modulation_type == "subtle":
            # 轻微相位调制
            phase_shift = random.uniform(-0.1, 0.1)
            filters.append(f"aphaser=in_gain={1+phase_shift}:out_gain={1-phase_shift}")

        elif modulation_type == "complex":
            # 复杂相位调制
            # 多级相位器
            for i in range(random.randint(2, 4)):
                rate = random.uniform(0.1, 2.0)
                depth = random.uniform(0.3, 0.8)
                filters.append(f"aphaser=in_gain=0.8:out_gain=0.8:delay={rate}:decay={depth}")

        return filters

    def generate_frequency_shifting(self, max_shift_hz: float = 50) -> List[str]:
        """生成频率偏移

        Args:
            max_shift_hz: 最大偏移量(Hz)

        Returns:
            音频滤镜列表
        """
        filters = []

        # 随机频率偏移
        shift_amount = random.uniform(-max_shift_hz, max_shift_hz)

        if abs(shift_amount) > 1:  # 只有偏移量足够大才应用
            # 使用重采样实现频率偏移
            # 注意：这是一个近似方法，真正的频率偏移需要更复杂的处理
            shift_ratio = 1 + (shift_amount / 44100)  # 假设44.1kHz采样率
            filters.append(f"aresample={int(44100 * shift_ratio)}")
            filters.append(f"aresample=44100")  # 恢复原始采样率

        return filters

    def generate_dynamic_range_modification(self, compression_type: str = "adaptive") -> List[str]:
        """生成动态范围修改

        Args:
            compression_type: 压缩类型

        Returns:
            音频滤镜列表
        """
        filters = []

        if compression_type == "adaptive":
            # 自适应压缩
            ratio = random.uniform(1.5, 4.0)
            threshold = random.uniform(-20, -10)
            attack = random.uniform(0.1, 1.0)
            release = random.uniform(0.5, 2.0)

            filters.append(f"compand=attacks={attack}:decays={release}:points=-80/-80|{threshold}/{threshold/ratio}|0/{0/ratio}")

        elif compression_type == "multiband":
            # 多频段压缩
            for band_name, (low_freq, high_freq) in list(self.freq_bands.items())[:3]:  # 只处理前3个频段
                ratio = random.uniform(1.2, 2.5)
                filters.append(f"highpass=f={low_freq}")
                filters.append(f"lowpass=f={high_freq}")
                filters.append(f"compand=attacks=0.1:decays=0.5:points=-80/-80|-15/{-15/ratio}|0/{0/ratio}")

        return filters

    def generate_stereo_field_manipulation(self) -> List[str]:
        """生成立体声场操作

        Returns:
            音频滤镜列表
        """
        filters = []

        manipulation_type = random.choice(["width", "position", "correlation"])

        if manipulation_type == "width":
            # 立体声宽度调整
            width = random.uniform(0.8, 1.2)
            filters.append(f"extrastereo=m={width}")

        elif manipulation_type == "position":
            # 声像位置调整
            pan_amount = random.uniform(-0.1, 0.1)
            filters.append(f"pan=stereo|c0={1+pan_amount}*c0+{pan_amount}*c1|c1={1-pan_amount}*c1+{-pan_amount}*c0")

        elif manipulation_type == "correlation":
            # 通道相关性调整
            decorrelation = random.uniform(0.1, 0.3)
            filters.append(f"haas=level_in=1:level_out={1-decorrelation}")

        return filters

    def generate_micro_pitch_modulation(self, max_cents: float = 10) -> List[str]:
        """生成微观音调调制

        Args:
            max_cents: 最大音分偏移

        Returns:
            音频滤镜列表
        """
        filters = []

        # 随机音调偏移
        pitch_shift = random.uniform(-max_cents, max_cents)

        if abs(pitch_shift) > 1:
            # 使用橡皮带算法进行音调调制
            pitch_factor = pitch_shift / 100.0  # 转换为比例
            filters.append(f"rubberband=pitch={pitch_factor}")

        return filters

    def apply_spectral_obfuscation(self, audio_info: Dict, strategy: str = "comprehensive") -> List[str]:
        """应用频谱混淆

        Args:
            audio_info: 音频信息
            strategy: 混淆策略

        Returns:
            音频滤镜链
        """
        filters = []
        sample_rate = int(audio_info.get("sample_rate", 44100))

        if strategy == "stealth":
            # 隐蔽策略：最小化修改
            filters.extend(self.generate_micro_pitch_modulation(5))
            filters.extend(self.generate_spectral_tilt())

        elif strategy == "moderate":
            # 中等策略：平衡修改和隐蔽性
            filters.extend(self.generate_frequency_domain_noise(sample_rate, "low"))
            filters.extend(self.generate_harmonic_distortion("low"))
            filters.extend(self.generate_phase_modulation("subtle"))
            filters.extend(self.generate_stereo_field_manipulation())

        elif strategy == "comprehensive":
            # 全面策略：最大程度混淆
            filters.extend(self.generate_frequency_domain_noise(sample_rate, "medium"))
            filters.extend(self.generate_harmonic_distortion("medium"))
            filters.extend(self.generate_spectral_tilt())
            filters.extend(self.generate_phase_modulation("complex"))
            filters.extend(self.generate_frequency_shifting(30))
            filters.extend(self.generate_dynamic_range_modification("adaptive"))
            filters.extend(self.generate_stereo_field_manipulation())
            filters.extend(self.generate_micro_pitch_modulation(8))

        # 随机化滤镜顺序以增加不可预测性
        if len(filters) > 1:
            random.shuffle(filters)

        return filters

    def calculate_spectral_complexity(self, filters: List[str]) -> Dict:
        """计算频谱复杂度

        Args:
            filters: 滤镜列表

        Returns:
            复杂度分析结果
        """
        complexity_score = 0
        filter_types = {
            "frequency": 0,
            "phase": 0,
            "dynamics": 0,
            "spatial": 0,
            "pitch": 0
        }

        # 分析滤镜类型
        for filter_str in filters:
            if any(f in filter_str for f in ["highpass", "lowpass", "bandpass", "treble", "bass"]):
                filter_types["frequency"] += 1
                complexity_score += 0.15

            if any(f in filter_str for f in ["aphaser", "phase"]):
                filter_types["phase"] += 1
                complexity_score += 0.25

            if any(f in filter_str for f in ["compand", "overdrive", "volume"]):
                filter_types["dynamics"] += 1
                complexity_score += 0.20

            if any(f in filter_str for f in ["pan", "extrastereo", "haas"]):
                filter_types["spatial"] += 1
                complexity_score += 0.15

            if any(f in filter_str for f in ["rubberband", "pitch"]):
                filter_types["pitch"] += 1
                complexity_score += 0.30

        return {
            "total_complexity": min(1.0, complexity_score),
            "filter_distribution": filter_types,
            "estimated_detection_evasion": {
                "frequency_domain": min(1.0, filter_types["frequency"] * 0.3),
                "phase_domain": min(1.0, filter_types["phase"] * 0.4),
                "temporal_domain": min(1.0, filter_types["dynamics"] * 0.25),
                "spatial_domain": min(1.0, filter_types["spatial"] * 0.3),
                "pitch_domain": min(1.0, filter_types["pitch"] * 0.5)
            }
        }


def create_spectral_evader(randomize: bool = True) -> SpectralEvader:
    """创建频谱逃避器实例"""
    seed = None if randomize else 42
    return SpectralEvader(seed)


def spectral_benchmark(audio_info: Dict, strategies: List[str] = None) -> Dict:
    """频谱混淆基准测试

    Args:
        audio_info: 音频信息
        strategies: 测试策略列表

    Returns:
        基准测试结果
    """
    if strategies is None:
        strategies = ["stealth", "moderate", "comprehensive"]

    evader = create_spectral_evader()
    results = {}

    for strategy in strategies:
        filters = evader.apply_spectral_obfuscation(audio_info, strategy)
        complexity = evader.calculate_spectral_complexity(filters)

        results[strategy] = {
            "filter_count": len(filters),
            "complexity_analysis": complexity,
            "recommended_for": {
                "stealth": "高敏感度平台，需要最小化检测风险",
                "moderate": "一般商业平台，平衡效果和风险",
                "comprehensive": "严格审核平台，需要最大程度混淆"
            }.get(strategy, "未知策略")
        }

    return results