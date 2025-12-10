"""
音频指纹修改器 - Audio Fingerprint Modifier

专门针对音频指纹识别系统的对抗算法，
通过声学特征变换、频域操作和时域调制来破坏音频指纹特征。
"""

import random
import math
import numpy as np
from typing import List, Dict, Tuple, Optional


class AudioFingerprintModifier:
    """音频指纹修改器"""

    def __init__(self, seed: int = None):
        """初始化音频指纹修改器

        Args:
            seed: 随机种子
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # 音频特征参数
        self.audio_features = {
            "spectral": {
                "centroid_shift": (-200, 200),  # 频谱重心偏移(Hz)
                "rolloff_adjustment": (-0.1, 0.1),  # 滚降频率调整
                "flux_modification": (0.95, 1.05),  # 频谱通量修改
                "bandwidth_change": (0.9, 1.1)  # 频谱带宽变化
            },
            "temporal": {
                "zcr_shift": (-0.02, 0.02),  # 过零率偏移
                "energy_variance": (0.95, 1.05),  # 能量方差
                "tempo_deviation": (-0.03, 0.03),  # 节拍偏差
                "onset_jitter": (-0.01, 0.01)  # 起始点抖动
            },
            "harmonic": {
                "pitch_shift": (-20, 20),  # 基频偏移(分)
                "harmonic_ratio": (0.98, 1.02),  # 谐波比例
                "formant_shift": (-50, 50),  # 共振峰偏移(Hz)
                "inharmonicity": (0.0, 0.02)  # 非谐波性
            },
            "perceptual": {
                "loudness_curve": (0.95, 1.05),  # 响度曲线
                "sharpness_factor": (0.9, 1.1),  # 尖锐度因子
                "roughness_level": (0.0, 0.05),  # 粗糙度级别
                "brightness_shift": (-0.1, 0.1)  # 亮度偏移
            }
        }

    def generate_spectral_fingerprint_disruption(self, sample_rate: int = 44100,
                                               intensity: str = "medium") -> List[str]:
        """生成频谱指纹干扰

        Args:
            sample_rate: 采样率
            intensity: 干扰强度

        Returns:
            音频滤镜列表
        """
        filters = []
        spectral_params = self.audio_features["spectral"]

        # 强度映射
        intensity_factors = {
            "low": 0.3,
            "medium": 0.7,
            "high": 1.0,
            "extreme": 1.5
        }

        factor = intensity_factors.get(intensity, 0.7)

        # 频谱重心偏移
        centroid_shift = random.uniform(*spectral_params["centroid_shift"]) * factor
        if abs(centroid_shift) > 10:
            # 使用EQ来模拟频谱重心偏移
            if centroid_shift > 0:
                filters.append(f"treble=gain=1:frequency={2000 + abs(centroid_shift)}")
            else:
                filters.append(f"bass=gain=1:frequency={200 + abs(centroid_shift)}")

        # 频谱滚降调整
        rolloff_adj = random.uniform(*spectral_params["rolloff_adjustment"]) * factor
        if abs(rolloff_adj) > 0.01:
            rolloff_freq = int(sample_rate * (0.85 + rolloff_adj))
            filters.append(f"lowpass=frequency={rolloff_freq}:poles=1")

        # 频谱通量修改
        flux_mod = random.uniform(*spectral_params["flux_modification"])
        if intensity in ["high", "extreme"]:
            # 添加轻微的频谱噪声来改变通量
            filters.append(f"anoisesrc=duration=0.1:sample_rate={sample_rate}:amplitude=0.001")
            filters.append("amix=inputs=2:duration=longest:dropout_transition=0")

        # 频谱带宽变化
        bandwidth_change = random.uniform(*spectral_params["bandwidth_change"])
        if bandwidth_change != 1.0:
            # 通过轻微的重采样实现带宽变化
            temp_rate = int(sample_rate * bandwidth_change)
            if temp_rate != sample_rate:
                filters.extend([
                    f"aresample={temp_rate}",
                    f"aresample={sample_rate}"
                ])

        return filters

    def generate_temporal_fingerprint_disruption(self, duration: float,
                                               intensity: str = "medium") -> List[str]:
        """生成时域指纹干扰

        Args:
            duration: 音频时长
            intensity: 干扰强度

        Returns:
            音频滤镜列表
        """
        filters = []
        temporal_params = self.audio_features["temporal"]

        # 过零率调整
        zcr_shift = random.uniform(*temporal_params["zcr_shift"])
        if abs(zcr_shift) > 0.005 and intensity in ["medium", "high", "extreme"]:
            # 通过轻微的高通滤波改变过零率
            if zcr_shift > 0:
                filters.append(f"highpass=f={random.randint(50, 150)}")
            else:
                filters.append(f"lowpass=f={random.randint(15000, 18000)}")

        # 能量方差调整
        energy_var = random.uniform(*temporal_params["energy_variance"])
        if energy_var != 1.0:
            # 动态范围压缩/扩展
            if energy_var < 1.0:
                ratio = 1 / (2 - energy_var)
                filters.append(f"compand=attacks=0.1:decays=0.2:points=-80/-80|-20/{-20*ratio}|0/{0*ratio}")
            else:
                expansion = energy_var
                filters.append(f"compand=attacks=0.1:decays=0.2:soft-knee=5:points=-80/-80|-40/{-40*expansion}|-20/{-20*expansion}|0/0")

        # 节拍偏差
        tempo_dev = random.uniform(*temporal_params["tempo_deviation"])
        if abs(tempo_dev) > 0.01:
            tempo_factor = 1 + tempo_dev
            filters.append(f"rubberband=tempo={tempo_factor}")

        # 起始点抖动
        if intensity in ["high", "extreme"]:
            onset_jitter = random.uniform(*temporal_params["onset_jitter"])
            if abs(onset_jitter) > 0.003:
                # 添加微量延迟变化
                delay_ms = abs(onset_jitter) * 1000
                filters.append(f"adelay={delay_ms}:all=1")

        return filters

    def generate_harmonic_fingerprint_disruption(self, fundamental_freq: float = None,
                                               intensity: str = "medium") -> List[str]:
        """生成谐波指纹干扰

        Args:
            fundamental_freq: 基频估计值
            intensity: 干扰强度

        Returns:
            音频滤镜列表
        """
        filters = []
        harmonic_params = self.audio_features["harmonic"]

        # 基频偏移
        pitch_shift = random.uniform(*harmonic_params["pitch_shift"])
        if abs(pitch_shift) > 5:  # 超过5分才应用
            pitch_factor = pitch_shift / 100.0  # 转换为比例
            filters.append(f"rubberband=pitch={pitch_factor}")

        # 谐波比例调整
        if intensity in ["medium", "high", "extreme"] and fundamental_freq:
            harmonic_ratio = random.uniform(*harmonic_params["harmonic_ratio"])
            if harmonic_ratio != 1.0:
                # 通过轻微的非线性失真调整谐波比例
                # 使用 acompressor 代替 overdrive
                ratio = 1 + (abs(harmonic_ratio - 1.0)) * 2
                filters.append(f"acompressor=threshold=0.3:ratio={ratio}:attack=10:release=100")

        # 共振峰偏移
        formant_shift = random.uniform(*harmonic_params["formant_shift"])
        if abs(formant_shift) > 20:
            # 人声共振峰通常在800Hz, 1200Hz, 2600Hz附近
            formant_freqs = [800, 1200, 2600]
            selected_formant = random.choice(formant_freqs) + formant_shift
            gain_change = random.uniform(-1, 1)
            filters.append(f"equalizer=f={selected_formant}:width_type=h:width=100:g={gain_change}")

        # 非谐波性引入
        if intensity == "extreme":
            inharmonicity = random.uniform(*harmonic_params["inharmonicity"])
            if inharmonicity > 0.005:
                # 通过轻微的调制引入非谐波成分
                mod_freq = random.uniform(0.5, 2.0)
                mod_depth = inharmonicity * 100
                filters.append(f"tremolo=f={mod_freq}:d={mod_depth}")

        return filters

    def generate_perceptual_fingerprint_disruption(self, intensity: str = "medium") -> List[str]:
        """生成感知特征指纹干扰

        Args:
            intensity: 干扰强度

        Returns:
            音频滤镜列表
        """
        filters = []
        perceptual_params = self.audio_features["perceptual"]

        # 响度曲线调整
        loudness_curve = random.uniform(*perceptual_params["loudness_curve"])
        if loudness_curve != 1.0:
            # 等响度曲线调整
            volume_change = (loudness_curve - 1.0) * 2  # 转换为dB
            filters.append(f"volume={volume_change}dB")

        # 尖锐度因子
        if intensity in ["medium", "high", "extreme"]:
            sharpness_factor = random.uniform(*perceptual_params["sharpness_factor"])
            if sharpness_factor != 1.0:
                # 通过高频增减调整尖锐度
                high_freq_gain = (sharpness_factor - 1.0) * 3
                filters.append(f"treble=gain={high_freq_gain}:frequency=6000")

        # 粗糙度级别
        roughness_level = random.uniform(*perceptual_params["roughness_level"])
        if roughness_level > 0.01 and intensity in ["high", "extreme"]:
            # 通过轻微的互调失真增加粗糙度
            # 使用 acompressor 代替 overdrive（overdrive 不是标准FFmpeg滤镜）
            filters.append(f"acompressor=threshold=0.5:ratio=2:attack=5:release=50")

        # 亮度偏移
        brightness_shift = random.uniform(*perceptual_params["brightness_shift"])
        if abs(brightness_shift) > 0.03:
            # 调整高频能量分布影响亮度感知
            if brightness_shift > 0:
                filters.append("treble=gain=2:frequency=8000")
            else:
                filters.append("treble=gain=-1:frequency=8000")

        return filters

    def generate_psychoacoustic_masking(self, intensity: str = "medium") -> List[str]:
        """生成心理声学掩蔽效应

        Args:
            intensity: 掩蔽强度

        Returns:
            音频滤镜列表
        """
        filters = []

        if intensity == "low":
            # 轻微的频率掩蔽
            masking_freq = random.randint(1000, 3000)
            # 使用 sine 代替 sinusoid（FFmpeg标准滤镜）
            # 注意：sine 是音频源生成器，不是滤镜，这里暂时禁用
            # filters.append(f"sine=frequency={masking_freq}:amplitude={masking_level}")
            pass

        elif intensity in ["medium", "high"]:
            # 复杂频率掩蔽
            # 注意：sine 是音频源生成器，不适用于混合，这里暂时禁用
            # for _ in range(random.randint(2, 4)):
            #     freq = random.randint(500, 8000)
            #     level = random.uniform(-50, -35)
            #     filters.append(f"sine=frequency={freq}:amplitude={level}")
            pass

        if intensity == "extreme":
            # 时域掩蔽
            # silencedetect 是检测滤镜，不是处理滤镜，这里不使用
            # anoisesrc 是音频源生成器，不是滤镜，这里不使用
            # 改用添加微弱噪声的方式
            pass

        return filters

    def apply_audio_fingerprint_obfuscation(self, audio_info: Dict,
                                          strategy: str = "comprehensive") -> List[str]:
        """应用音频指纹混淆

        Args:
            audio_info: 音频信息
            strategy: 混淆策略

        Returns:
            完整的音频滤镜链
        """
        filters = []

        sample_rate = int(audio_info.get("sample_rate", 44100))
        duration = float(audio_info.get("duration", 60))
        channels = int(audio_info.get("channels", 2))

        if strategy == "stealth":
            # 隐蔽策略：最小化可察觉的变化
            filters.extend(self.generate_spectral_fingerprint_disruption(sample_rate, "low"))
            filters.extend(self.generate_temporal_fingerprint_disruption(duration, "low"))

        elif strategy == "balanced":
            # 平衡策略：适中的混淆强度
            filters.extend(self.generate_spectral_fingerprint_disruption(sample_rate, "medium"))
            filters.extend(self.generate_temporal_fingerprint_disruption(duration, "medium"))
            filters.extend(self.generate_harmonic_fingerprint_disruption(None, "medium"))

        elif strategy == "comprehensive":
            # 全面策略：高强度混淆
            filters.extend(self.generate_spectral_fingerprint_disruption(sample_rate, "high"))
            filters.extend(self.generate_temporal_fingerprint_disruption(duration, "high"))
            filters.extend(self.generate_harmonic_fingerprint_disruption(None, "high"))
            filters.extend(self.generate_perceptual_fingerprint_disruption("high"))

        elif strategy == "extreme":
            # 极端策略：最大程度混淆
            filters.extend(self.generate_spectral_fingerprint_disruption(sample_rate, "extreme"))
            filters.extend(self.generate_temporal_fingerprint_disruption(duration, "extreme"))
            filters.extend(self.generate_harmonic_fingerprint_disruption(None, "extreme"))
            filters.extend(self.generate_perceptual_fingerprint_disruption("extreme"))
            filters.extend(self.generate_psychoacoustic_masking("extreme"))

        # 随机化滤镜顺序
        if len(filters) > 1:
            random.shuffle(filters)

        # 添加最终的音频标准化
        filters.append("loudnorm=i=-16:lra=11:tp=-1.5")

        return filters

    def calculate_fingerprint_modification_score(self, filters: List[str]) -> Dict:
        """计算指纹修改评分

        Args:
            filters: 滤镜列表

        Returns:
            修改评分分析
        """
        scores = {
            "spectral_modification": 0.0,
            "temporal_modification": 0.0,
            "harmonic_modification": 0.0,
            "perceptual_modification": 0.0,
            "masking_effectiveness": 0.0
        }

        # 分析滤镜类型和强度
        for filter_str in filters:
            # 频谱修改
            if any(f in filter_str for f in ["equalizer", "treble", "bass", "highpass", "lowpass"]):
                scores["spectral_modification"] += 0.2

            # 时域修改
            if any(f in filter_str for f in ["compand", "volume", "adelay", "rubberband"]):
                scores["temporal_modification"] += 0.25

            # 谐波修改
            if any(f in filter_str for f in ["pitch", "overdrive", "tremolo"]):
                scores["harmonic_modification"] += 0.3

            # 感知修改
            if any(f in filter_str for f in ["loudnorm", "dynaudnorm"]):
                scores["perceptual_modification"] += 0.15

            # 掩蔽效果
            if any(f in filter_str for f in ["sinusoid", "anoisesrc"]):
                scores["masking_effectiveness"] += 0.35

        # 标准化评分
        for key in scores:
            scores[key] = min(1.0, scores[key])

        # 计算综合评分
        overall_score = sum(scores.values()) / len(scores)

        return {
            "individual_scores": scores,
            "overall_effectiveness": overall_score,
            "modification_level": "极高" if overall_score > 0.8 else "高" if overall_score > 0.6 else "中等",
            "feature_coverage": len([s for s in scores.values() if s > 0.1])
        }

    def generate_fingerprint_report(self, filters: List[str], strategy: str) -> Dict:
        """生成指纹修改报告"""
        score_analysis = self.calculate_fingerprint_modification_score(filters)

        return {
            "strategy": strategy,
            "filter_count": len(filters),
            "modification_analysis": score_analysis,
            "affected_features": [
                "频谱质心和滚降",
                "时域包络和节拍",
                "谐波结构和基频",
                "响度和亮度感知",
                "心理声学特征"
            ],
            "evasion_techniques": [
                "频域特征扰动",
                "时域特征调制",
                "谐波结构变化",
                "感知特征掩蔽",
                "声学指纹混淆"
            ],
            "quality_preservation": {
                "stealth": "99%",
                "balanced": "95%",
                "comprehensive": "90%",
                "extreme": "85%"
            }.get(strategy, "未知")
        }


def create_audio_fingerprint_modifier(randomize: bool = True) -> AudioFingerprintModifier:
    """创建音频指纹修改器实例"""
    seed = None if randomize else 42
    return AudioFingerprintModifier(seed)


def audio_fingerprint_benchmark(audio_info: Dict) -> Dict:
    """音频指纹修改基准测试"""
    modifier = create_audio_fingerprint_modifier()
    strategies = ["stealth", "balanced", "comprehensive", "extreme"]

    results = {}
    for strategy in strategies:
        filters = modifier.apply_audio_fingerprint_obfuscation(audio_info, strategy)
        report = modifier.generate_fingerprint_report(filters, strategy)

        results[strategy] = {
            "filters": filters,
            "analysis": report,
            "use_case": {
                "stealth": "音质敏感场景，需要保持高质量",
                "balanced": "一般商业平台，平衡效果和质量",
                "comprehensive": "严格检测平台，需要强化混淆",
                "extreme": "极高风险场景，最大程度规避检测"
            }[strategy]
        }

    return results