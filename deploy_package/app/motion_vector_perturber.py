"""
运动矢量扰动器 - Motion Vector Perturber

专门针对基于运动矢量分析的视频指纹识别，
通过编码参数调整、预测模式干扰和空间特征变换来破坏运动估计模式。
"""

import random
import math
import numpy as np
from typing import List, Dict, Tuple, Optional


class MotionVectorPerturber:
    """运动矢量扰动器"""

    def __init__(self, seed: int = None):
        """初始化运动矢量扰动器

        Args:
            seed: 随机种子
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # 编码参数配置
        self.encoding_params = {
            "motion_estimation": {
                "me_method": ["dia", "hex", "umh", "esa", "tesa"],
                "me_range": (8, 32),
                "subq": (4, 10),
                "refs": (1, 5)
            },
            "partitioning": {
                "partition_modes": [
                    "+parti8x8", "+parti4x4", "+partp8x8", "+partb8x8",
                    "+parti8x8+parti4x4", "+partp8x8+partb8x8"
                ],
                "min_partition_size": (4, 16),
                "max_partition_size": (16, 64)
            },
            "prediction": {
                "weighted_pred": [0, 1, 2],
                "direct_pred": ["none", "spatial", "temporal", "auto"],
                "mixed_refs": [0, 1]
            }
        }

    def generate_motion_estimation_chaos(self, video_resolution: Tuple[int, int],
                                       complexity: str = "medium") -> List[str]:
        """生成运动估计混乱参数

        Args:
            video_resolution: 视频分辨率 (width, height)
            complexity: 混乱复杂度

        Returns:
            FFmpeg x264参数列表
        """
        params = []
        width, height = video_resolution

        complexity_levels = {
            "low": {"variations": 2, "range_factor": 1.2},
            "medium": {"variations": 4, "range_factor": 1.8},
            "high": {"variations": 6, "range_factor": 2.5}
        }

        level = complexity_levels.get(complexity, complexity_levels["medium"])

        # 运动搜索方法随机化
        me_methods = self.encoding_params["motion_estimation"]["me_method"]
        selected_method = random.choice(me_methods)
        params.append(f"me={selected_method}")

        # 搜索范围随机化
        base_range = max(16, min(width, height) // 40)  # 基于分辨率的基础范围
        me_range = int(base_range * random.uniform(0.8, level["range_factor"]))
        me_range = max(8, min(32, me_range))
        params.append(f"merange={me_range}")

        # 子像素运动估计精度
        subq_values = list(range(*self.encoding_params["motion_estimation"]["subq"]))
        subq = random.choice(subq_values)
        params.append(f"subme={subq}")

        # 参考帧数量
        refs = random.randint(*self.encoding_params["motion_estimation"]["refs"])
        params.append(f"ref={refs}")

        return params

    def generate_partition_disruption(self, complexity: str = "medium") -> List[str]:
        """生成分区模式干扰

        Args:
            complexity: 干扰复杂度

        Returns:
            FFmpeg分区参数列表
        """
        params = []

        # 分区模式选择
        partition_modes = self.encoding_params["partitioning"]["partition_modes"]

        if complexity == "low":
            # 简单分区干扰
            selected_partitions = random.choice(partition_modes)
            params.append(f"partitions={selected_partitions}")

        elif complexity == "medium":
            # 中等复杂度：组合多种分区模式
            selected_partitions = random.choice(partition_modes)
            params.append(f"partitions={selected_partitions}")

            # 添加分区大小限制
            min_size = random.choice([4, 8])
            params.append(f"4x4mv={1 if min_size == 4 else 0}")

        else:  # high complexity
            # 高复杂度：最大化分区多样性
            selected_partitions = random.choice(partition_modes[-2:])  # 选择最复杂的分区模式
            params.append(f"partitions={selected_partitions}")
            params.append("4x4mv=1")

            # 添加宏块决策阈值调整
            mb_tree = random.choice([0, 1])
            params.append(f"mbtree={mb_tree}")

        return params

    def generate_prediction_mode_chaos(self, frame_count: int, complexity: str = "medium") -> List[str]:
        """生成预测模式混乱

        Args:
            frame_count: 总帧数
            complexity: 混乱复杂度

        Returns:
            FFmpeg预测参数列表
        """
        params = []

        # 权重预测
        weighted_pred = random.choice(self.encoding_params["prediction"]["weighted_pred"])
        params.append(f"weightp={weighted_pred}")

        # 直接预测模式
        direct_pred = random.choice(self.encoding_params["prediction"]["direct_pred"])
        if direct_pred != "none":
            params.append(f"direct={direct_pred}")

        # 混合参考帧
        if complexity in ["medium", "high"]:
            mixed_refs = random.choice(self.encoding_params["prediction"]["mixed_refs"])
            params.append(f"mixed-refs={mixed_refs}")

        # B帧设置（影响运动矢量模式）
        if complexity == "high":
            bframes = random.randint(2, 8)
            b_adapt = random.randint(0, 2)
            params.extend([f"bframes={bframes}", f"b-adapt={b_adapt}"])

            # B帧偏置
            b_bias = random.randint(-10, 10)
            params.append(f"b-bias={b_bias}")

        return params

    def generate_keyframe_disruption(self, fps: float, duration: float,
                                   pattern_type: str = "irregular") -> List[str]:
        """生成关键帧干扰模式

        Args:
            fps: 帧率
            duration: 视频时长
            pattern_type: 模式类型

        Returns:
            FFmpeg关键帧参数列表
        """
        params = []
        total_frames = int(fps * duration)

        if pattern_type == "regular":
            # 规律性关键帧，但间隔随机化
            keyint = random.randint(int(fps), int(fps * 3))  # 1-3秒间隔
            params.append(f"keyint={keyint}")

        elif pattern_type == "irregular":
            # 不规律关键帧分布
            min_keyint = max(1, int(fps * 0.5))  # 最小0.5秒
            max_keyint = int(fps * 5)  # 最大5秒
            params.extend([f"keyint={max_keyint}", f"min-keyint={min_keyint}"])

            # 场景切换检测阈值调整
            scenecut = random.randint(20, 60)
            params.append(f"scenecut={scenecut}")

        elif pattern_type == "adaptive":
            # 自适应关键帧，根据内容复杂度
            keyint = int(fps * random.uniform(1.5, 4.0))
            params.append(f"keyint={keyint}")

            # 启用自适应量化
            aq_mode = random.randint(1, 3)
            aq_strength = random.uniform(0.8, 1.5)
            params.extend([f"aq-mode={aq_mode}", f"aq-strength={aq_strength:.1f}"])

        return params

    def generate_rate_control_perturbation(self, target_bitrate: int,
                                         method: str = "variable") -> List[str]:
        """生成码率控制扰动

        Args:
            target_bitrate: 目标码率(bps)
            method: 控制方法

        Returns:
            FFmpeg码率控制参数
        """
        params = []

        if method == "constant":
            # CBR模式扰动
            bitrate_variation = random.uniform(0.9, 1.1)
            adjusted_bitrate = int(target_bitrate * bitrate_variation)
            params.extend([
                f"bitrate={adjusted_bitrate // 1000}",
                "nal-hrd=cbr",
                f"vbv-maxrate={adjusted_bitrate // 1000}",
                f"vbv-bufsize={adjusted_bitrate // 500}"  # 2秒缓冲
            ])

        elif method == "variable":
            # VBR模式扰动
            crf = random.randint(18, 28)
            params.append(f"crf={crf}")

            # 码率范围限制
            max_bitrate = int(target_bitrate * random.uniform(1.2, 2.0))
            params.append(f"vbv-maxrate={max_bitrate // 1000}")

        elif method == "two_pass":
            # 两遍编码模式
            avg_bitrate = int(target_bitrate * random.uniform(0.8, 1.2))
            params.append(f"bitrate={avg_bitrate // 1000}")

            # 第二遍编码优化参数
            params.extend([
                "pass=2",
                f"stats=x264_stats_{random.randint(1000, 9999)}.log"
            ])

        return params

    def generate_entropy_coding_variation(self, complexity: str = "medium") -> List[str]:
        """生成熵编码变化

        Args:
            complexity: 变化复杂度

        Returns:
            FFmpeg熵编码参数
        """
        params = []

        # CABAC/CAVLC选择
        if complexity in ["medium", "high"]:
            cabac = random.choice([0, 1])
            params.append(f"cabac={cabac}")

        # 去块滤波参数
        deblock_alpha = random.randint(-3, 3)
        deblock_beta = random.randint(-3, 3)
        params.append(f"deblock={deblock_alpha},{deblock_beta}")

        # 8x8 DCT变换
        if complexity == "high":
            dct8x8 = random.choice([0, 1])
            params.append(f"8x8dct={dct8x8}")

        return params

    def apply_motion_vector_obfuscation(self, video_info: Dict,
                                      obfuscation_level: str = "comprehensive") -> Dict:
        """应用运动矢量混淆

        Args:
            video_info: 视频信息
            obfuscation_level: 混淆级别

        Returns:
            完整的编码参数配置
        """
        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))
        fps = float(video_info.get("fps", 25))
        duration = float(video_info.get("duration", 60))
        bitrate = int(video_info.get("bitrate", 2000000))

        # 根据混淆级别确定复杂度
        complexity_map = {
            "minimal": "low",
            "balanced": "medium",
            "comprehensive": "high",
            "extreme": "high"
        }

        complexity = complexity_map.get(obfuscation_level, "medium")

        # 生成各种混淆参数
        me_params = self.generate_motion_estimation_chaos((width, height), complexity)
        partition_params = self.generate_partition_disruption(complexity)
        prediction_params = self.generate_prediction_mode_chaos(int(fps * duration), complexity)
        keyframe_params = self.generate_keyframe_disruption(fps, duration, "irregular")

        # 码率控制选择
        rc_method = random.choice(["constant", "variable"])
        rc_params = self.generate_rate_control_perturbation(bitrate, rc_method)

        # 熵编码参数
        entropy_params = self.generate_entropy_coding_variation(complexity)

        # 组装完整参数
        x264_params = []
        x264_params.extend(me_params)
        x264_params.extend(partition_params)
        x264_params.extend(prediction_params)
        x264_params.extend(keyframe_params)
        x264_params.extend(entropy_params)

        # 添加特殊的运动矢量干扰参数
        if obfuscation_level == "extreme":
            # 极端模式：最大程度干扰运动估计
            x264_params.extend([
                "trellis=2",  # 全面格状量化
                "nr=5",       # 降噪预处理
                "deadzone-inter=15",  # 帧间死区调整
                "deadzone-intra=15",  # 帧内死区调整
                f"chroma-qp-offset={random.randint(-3, 3)}"  # 色度量化偏移
            ])

        return {
            "x264_params": ":".join(x264_params),
            "codec_params": {
                "preset": random.choice(["ultrafast", "veryfast", "fast", "medium"]),
                "tune": random.choice(["film", "animation", "grain", "stillimage"]) if random.random() < 0.3 else None
            },
            "rate_control": rc_params,
            "complexity_score": self._calculate_complexity_score(x264_params),
            "estimated_mv_disruption": "极高" if obfuscation_level == "extreme" else "高" if complexity == "high" else "中等"
        }

    def _calculate_complexity_score(self, params: List[str]) -> float:
        """计算复杂度评分"""
        score = 0.0
        weight_map = {
            "me": 0.15,
            "merange": 0.1,
            "subme": 0.12,
            "partitions": 0.2,
            "bframes": 0.15,
            "ref": 0.1,
            "cabac": 0.05,
            "trellis": 0.13
        }

        for param in params:
            for key, weight in weight_map.items():
                if param.startswith(key):
                    score += weight

        return min(1.0, score)

    def generate_motion_vector_report(self, params_dict: Dict) -> Dict:
        """生成运动矢量混淆报告"""
        return {
            "obfuscation_summary": {
                "total_parameters": len(params_dict["x264_params"].split(":")),
                "complexity_score": params_dict["complexity_score"],
                "disruption_level": params_dict["estimated_mv_disruption"]
            },
            "affected_systems": [
                "运动估计算法",
                "宏块分割决策",
                "帧间预测模式",
                "码率控制策略",
                "熵编码优化"
            ],
            "evasion_techniques": [
                "运动搜索范围随机化",
                "子像素估计精度变化",
                "分区模式多样化",
                "预测模式干扰",
                "关键帧模式扰动"
            ]
        }


def create_motion_vector_perturber(randomize: bool = True) -> MotionVectorPerturber:
    """创建运动矢量扰动器实例"""
    seed = None if randomize else 42
    return MotionVectorPerturber(seed)


def motion_vector_stress_test(video_info: Dict) -> Dict:
    """运动矢量混淆压力测试"""
    perturber = create_motion_vector_perturber()
    levels = ["minimal", "balanced", "comprehensive", "extreme"]

    results = {}
    for level in levels:
        params = perturber.apply_motion_vector_obfuscation(video_info, level)
        report = perturber.generate_motion_vector_report(params)

        results[level] = {
            "parameters": params,
            "analysis": report,
            "recommended_use": {
                "minimal": "低风险场景，保持编码效率",
                "balanced": "中等风险场景，平衡效果和性能",
                "comprehensive": "高风险场景，强化混淆效果",
                "extreme": "极高风险场景，最大程度干扰"
            }[level]
        }

    return results