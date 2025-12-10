"""
时序特征混淆器 - Temporal Feature Obfuscator

专门针对时序模式检测的对抗算法，通过非线性时间变换、
微观时序调整和帧级别操作来破坏时间域特征提取。
"""

import random
import math
from typing import List, Dict, Tuple
import numpy as np


class TemporalObfuscator:
    """时序特征混淆器"""

    def __init__(self, seed: int = None):
        """初始化时序混淆器

        Args:
            seed: 随机种子，None表示使用真随机
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

    def generate_nonlinear_speed_curve(self, duration: float, segments: int = None) -> str:
        """生成非线性速度变化曲线

        Args:
            duration: 视频总时长(秒)
            segments: 分段数量，None表示自动计算

        Returns:
            FFmpeg setpts表达式
        """
        if segments is None:
            segments = max(3, int(duration / 10))  # 每10秒一个分段

        # 生成随机速度控制点
        time_points = np.linspace(0, duration, segments + 1)
        speed_factors = []

        for i in range(segments):
            # 速度变化范围: 0.95-1.05 (±5%)
            base_speed = 1.0
            variation = random.uniform(-0.05, 0.05)

            # 添加周期性变化模拟自然节奏
            cycle_factor = math.sin(2 * math.pi * i / segments) * 0.01

            speed = base_speed + variation + cycle_factor
            speed_factors.append(max(0.9, min(1.1, speed)))  # 限制范围

        # 构建正确的嵌套条件表达式
        # FFmpeg语法: if(condition, true_value, false_value)
        pts_expr = "1.0"  # 默认速度因子

        # 从最后一个分段开始，向前构建嵌套的if表达式
        for i in reversed(range(segments)):
            t_end = time_points[i + 1]
            speed = speed_factors[i]

            # 构建: if(lt(t, t_end), speed_factor, previous_expr)
            pts_expr = f"if(lt(t,{t_end:.3f}),{speed:.6f},{pts_expr})"

        # 最终表达式：将条件速度因子乘以PTS
        final_expr = f"({pts_expr})*PTS"

        return final_expr

    def generate_micro_temporal_jitter(self, intensity: str = "medium") -> List[str]:
        """生成微观时序抖动滤镜

        Args:
            intensity: 抖动强度 (low/medium/high)

        Returns:
            FFmpeg滤镜列表
        """
        filters = []

        # 强度参数映射
        jitter_params = {
            "low": {"amplitude": 0.001, "frequency": 0.1},
            "medium": {"amplitude": 0.003, "frequency": 0.2},
            "high": {"amplitude": 0.008, "frequency": 0.5}
        }

        params = jitter_params.get(intensity, jitter_params["medium"])

        # 时间抖动表达式
        jitter_freq = random.uniform(0.05, params["frequency"])
        jitter_amp = random.uniform(0.001, params["amplitude"])

        # 使用sin函数创建时间抖动 (使用数值pi而不是PI)
        jitter_expr = f"PTS+{jitter_amp:.6f}*sin(2*3.14159*{jitter_freq:.6f}*t)"
        filters.append(f"setpts={jitter_expr}")

        return filters

    def generate_frame_pattern_disruption(self, fps: float, duration: float) -> List[str]:
        """生成帧模式干扰

        Args:
            fps: 视频帧率
            duration: 视频时长

        Returns:
            FFmpeg滤镜列表
        """
        filters = []
        total_frames = int(fps * duration)

        # 随机帧丢弃模式
        drop_pattern = []
        for i in range(total_frames):
            # 0.1% 概率丢帧，但避免连续丢帧
            if random.random() < 0.001 and i > 0 and not drop_pattern[-1] if drop_pattern else True:
                drop_pattern.append(False)
            else:
                drop_pattern.append(True)

        # 转换为FFmpeg select表达式
        if not all(drop_pattern):
            # 创建帧选择表达式
            keep_frames = [str(i) for i, keep in enumerate(drop_pattern) if keep]
            if len(keep_frames) < total_frames * 0.99:  # 确保不丢失太多帧
                select_expr = f"not(eq(n,{'+'.join(keep_frames[:int(total_frames*0.001)])}))"
                filters.append(f"select='{select_expr}'")

        # 帧重复模式 - 使用 tblend 实现帧混合效果
        if random.random() < 0.3:  # 30%概率添加帧混合
            blend_factor = random.uniform(0.1, 0.3)
            filters.append(f"tblend=all_mode=average:all_opacity={blend_factor:.3f}")

        return filters

    def generate_temporal_frequency_modulation(self, base_fps: float) -> str:
        """生成时序频率调制

        Args:
            base_fps: 基础帧率

        Returns:
            fps滤镜表达式
        """
        # 创建轻微的帧率变化
        fps_variation = random.uniform(-0.5, 0.5)
        target_fps = max(15.0, min(60.0, base_fps + fps_variation))

        return f"fps={target_fps}"

    def create_temporal_signature_mask(self, duration: float) -> Dict:
        """创建时序签名掩码

        用于掩盖原始视频的时序特征模式

        Args:
            duration: 视频时长

        Returns:
            时序掩码配置
        """
        # 分析时长特征
        signature_windows = []
        window_size = random.uniform(5.0, 15.0)  # 5-15秒窗口

        current_time = 0.0
        while current_time < duration:
            window_end = min(current_time + window_size, duration)

            # 为每个窗口生成独特的时序变换
            transform = {
                "start_time": current_time,
                "end_time": window_end,
                "speed_factor": random.uniform(0.98, 1.02),
                "jitter_amplitude": random.uniform(0.001, 0.005),
                "micro_cuts": random.randint(0, 2)
            }

            signature_windows.append(transform)
            current_time = window_end
            window_size = random.uniform(5.0, 15.0)  # 重新随机化窗口大小

        return {
            "windows": signature_windows,
            "global_offset": random.uniform(-0.1, 0.1),
            "complexity_score": len(signature_windows)
        }

    def apply_advanced_temporal_obfuscation(self, video_info: Dict, intensity: str = "medium") -> List[str]:
        """应用高级时序混淆

        Args:
            video_info: 视频信息字典
            intensity: 混淆强度

        Returns:
            完整的时序混淆滤镜链
        """
        filters = []

        duration = float(video_info.get("duration", 60))
        fps = float(video_info.get("fps", 25))

        # 1. 速度变化 - 使用简单的随机速度因子
        speed_factor = random.uniform(0.98, 1.02)  # ±2%的速度变化
        filters.append(f"setpts={speed_factor}*PTS")

        # 2. 微观时序抖动 - 暂时使用简单的微调
        if intensity in ["medium", "high"]:
            jitter_factor = random.uniform(0.999, 1.001)  # 微小的时间抖动
            filters.append(f"setpts=PTS*{jitter_factor}")

        # 3. 帧模式干扰
        frame_filters = self.generate_frame_pattern_disruption(fps, duration)
        filters.extend(frame_filters)

        # 4. 时序频率调制
        fps_filter = self.generate_temporal_frequency_modulation(fps)
        filters.append(fps_filter)

        return filters

    def calculate_temporal_entropy(self, filters: List[str]) -> float:
        """计算时序熵值

        用于评估时序混淆的复杂度

        Args:
            filters: 滤镜列表

        Returns:
            时序熵值 (0-1)
        """
        entropy = 0.0

        # 基于滤镜数量和类型计算熵值
        filter_weights = {
            "setpts": 0.3,
            "select": 0.2,
            "fps": 0.1,
            "dup": 0.15,
            "jitter": 0.25
        }

        for filter_str in filters:
            for filter_type, weight in filter_weights.items():
                if filter_type in filter_str.lower():
                    entropy += weight

        return min(1.0, entropy)


def create_temporal_obfuscator(randomize: bool = True) -> TemporalObfuscator:
    """创建时序混淆器实例"""
    seed = None if randomize else 42
    return TemporalObfuscator(seed)


def temporal_stress_test(input_video_info: Dict, iterations: int = 5) -> List[Dict]:
    """时序混淆压力测试

    Args:
        input_video_info: 输入视频信息
        iterations: 测试迭代次数

    Returns:
        每次迭代的结果统计
    """
    results = []
    obfuscator = create_temporal_obfuscator()

    for i in range(iterations):
        filters = obfuscator.apply_advanced_temporal_obfuscation(input_video_info)
        entropy = obfuscator.calculate_temporal_entropy(filters)

        result = {
            "iteration": i + 1,
            "filter_count": len(filters),
            "temporal_entropy": entropy,
            "complexity_rating": "高" if entropy > 0.7 else "中等" if entropy > 0.4 else "低",
            "filters": filters
        }

        results.append(result)

    return results