"""
智能策略选择器 - Intelligent Strategy Selector

基于视频特征、平台特点和风险评估，自动选择最优的对抗策略组合
使用启发式规则和评分系统进行决策
"""

import json
import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict


@dataclass
class StrategyRecommendation:
    """策略推荐结果"""
    strategy_name: str
    confidence_score: float
    reasoning: List[str]
    estimated_effectiveness: float
    estimated_quality_retention: float
    processing_time_estimate: str
    risk_level: str


class IntelligentStrategySelector:
    """智能策略选择器"""

    def __init__(self):
        """初始化选择器"""

        # 平台检测特征权重
        self.platform_weights = {
            "douyin": {
                "temporal_features": 0.25,      # 时序特征权重
                "spectral_features": 0.20,      # 频谱特征权重
                "motion_vectors": 0.25,         # 运动矢量权重
                "audio_fingerprint": 0.15,      # 音频指纹权重
                "visual_features": 0.15         # 视觉特征权重
            },
            "kuaishou": {
                "temporal_features": 0.20,
                "spectral_features": 0.15,
                "motion_vectors": 0.30,
                "audio_fingerprint": 0.20,
                "visual_features": 0.15
            },
            "bilibili": {
                "temporal_features": 0.15,
                "spectral_features": 0.25,
                "motion_vectors": 0.20,
                "audio_fingerprint": 0.25,
                "visual_features": 0.15
            },
            "universal": {
                "temporal_features": 0.20,
                "spectral_features": 0.20,
                "motion_vectors": 0.20,
                "audio_fingerprint": 0.20,
                "visual_features": 0.20
            }
        }

        # 视频类型特征
        self.content_types = {
            "talking_head": {  # 口播类
                "motion_complexity": "low",
                "audio_importance": "high",
                "visual_simplicity": "high"
            },
            "vlog": {  # VLOG类
                "motion_complexity": "medium",
                "audio_importance": "high",
                "visual_simplicity": "medium"
            },
            "gameplay": {  # 游戏类
                "motion_complexity": "high",
                "audio_importance": "medium",
                "visual_simplicity": "low"
            },
            "music": {  # 音乐类
                "motion_complexity": "low",
                "audio_importance": "critical",
                "visual_simplicity": "high"
            },
            "education": {  # 教育类
                "motion_complexity": "low",
                "audio_importance": "high",
                "visual_simplicity": "medium"
            },
            "mixed": {  # 混合类
                "motion_complexity": "medium",
                "audio_importance": "medium",
                "visual_simplicity": "medium"
            }
        }

    def analyze_video_complexity(self, video_info: Dict) -> Dict:
        """分析视频复杂度

        Args:
            video_info: 视频基本信息

        Returns:
            复杂度分析结果
        """
        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))
        fps = float(video_info.get("fps", 25))
        duration = float(video_info.get("duration", 60))
        bitrate = int(video_info.get("bitrate", 2000000))

        # 分辨率复杂度
        pixel_count = width * height
        resolution_score = min(1.0, pixel_count / (3840 * 2160))  # 4K为满分

        # 帧率复杂度
        fps_score = min(1.0, fps / 60)  # 60fps为满分

        # 码率复杂度
        bitrate_score = min(1.0, bitrate / 10000000)  # 10Mbps为满分

        # 时长复杂度
        duration_score = min(1.0, math.log10(duration + 1) / math.log10(600))  # 10分钟为满分

        # 综合复杂度
        overall_complexity = (
            resolution_score * 0.3 +
            fps_score * 0.2 +
            bitrate_score * 0.3 +
            duration_score * 0.2
        )

        return {
            "resolution_complexity": resolution_score,
            "framerate_complexity": fps_score,
            "bitrate_complexity": bitrate_score,
            "duration_complexity": duration_score,
            "overall_complexity": overall_complexity,
            "complexity_level": (
                "极高" if overall_complexity > 0.8 else
                "高" if overall_complexity > 0.6 else
                "中等" if overall_complexity > 0.4 else
                "低"
            )
        }

    def detect_content_type(self, video_info: Dict, audio_info: Dict) -> str:
        """检测内容类型

        Args:
            video_info: 视频信息
            audio_info: 音频信息

        Returns:
            内容类型
        """
        # 基于启发式规则检测内容类型
        bitrate = int(video_info.get("bitrate", 2000000))
        fps = float(video_info.get("fps", 25))
        sample_rate = int(audio_info.get("sample_rate", 44100))

        # 高帧率 + 高码率 = 游戏类
        if fps >= 50 and bitrate > 5000000:
            return "gameplay"

        # 高音频采样率 = 音乐类
        if sample_rate >= 48000 and bitrate < 3000000:
            return "music"

        # 中等参数 = VLOG/教育类
        if 20 <= fps <= 30 and 2000000 <= bitrate <= 5000000:
            return random.choice(["vlog", "education", "talking_head"])

        # 默认混合类
        return "mixed"

    def assess_detection_risk(self, video_info: Dict, audio_info: Dict,
                             platform: str = "douyin") -> Dict:
        """评估检测风险

        Args:
            video_info: 视频信息
            audio_info: 音频信息
            platform: 目标平台

        Returns:
            风险评估结果
        """
        risk_factors = []
        risk_score = 0.0

        # 视频特征风险
        width = int(video_info.get("width", 1920))
        height = int(video_info.get("height", 1080))
        bitrate = int(video_info.get("bitrate", 2000000))

        if width >= 1920 and height >= 1080:
            risk_factors.append("高分辨率视频（特征明显）")
            risk_score += 0.15

        if bitrate > 5000000:
            risk_factors.append("高码率视频（编码特征明显）")
            risk_score += 0.15

        # 音频特征风险
        sample_rate = int(audio_info.get("sample_rate", 44100))
        channels = int(audio_info.get("channels", 2))

        if sample_rate >= 48000:
            risk_factors.append("高质量音频（音频指纹明显）")
            risk_score += 0.1

        if channels > 2:
            risk_factors.append("多声道音频（声学特征明显）")
            risk_score += 0.1

        # 平台特定风险
        platform_risk = {
            "douyin": 0.3,      # 抖音检测较严格
            "kuaishou": 0.25,   # 快手检测中等
            "bilibili": 0.2,    # B站检测较宽松
            "universal": 0.25   # 通用平台
        }

        risk_score += platform_risk.get(platform, 0.25)

        # 确定风险等级
        if risk_score >= 0.7:
            risk_level = "极高"
        elif risk_score >= 0.5:
            risk_level = "高"
        elif risk_score >= 0.3:
            risk_level = "中等"
        else:
            risk_level = "低"

        return {
            "risk_score": min(1.0, risk_score),
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "platform": platform
        }

    def calculate_strategy_score(self, strategy_name: str, video_complexity: Dict,
                                 risk_assessment: Dict, content_type: str,
                                 platform: str) -> Tuple[float, List[str]]:
        """计算策略评分

        Args:
            strategy_name: 策略名称
            video_complexity: 视频复杂度
            risk_assessment: 风险评估
            content_type: 内容类型
            platform: 目标平台

        Returns:
            (评分, 推理依据)
        """
        score = 0.5  # 基础分
        reasoning = []

        complexity_level = video_complexity["overall_complexity"]
        risk_score = risk_assessment["risk_score"]

        # 策略适用性规则
        if strategy_name == "douyin_stealth":
            # 隐蔽模式：适合高复杂度、音质敏感内容
            if complexity_level > 0.6:
                score += 0.2
                reasoning.append("高复杂度视频，隐蔽模式可保持质量")

            if content_type in ["music", "talking_head"]:
                score += 0.15
                reasoning.append(f"{content_type}类内容，音质优先")

            if risk_score < 0.4:
                score -= 0.1
                reasoning.append("风险较低，可用更激进策略")

        elif strategy_name == "douyin_standard":
            # 标准模式：平衡效果和质量
            if 0.4 <= complexity_level <= 0.7:
                score += 0.25
                reasoning.append("中等复杂度，标准模式最佳平衡")

            if 0.3 <= risk_score <= 0.6:
                score += 0.2
                reasoning.append("中等风险，标准对抗策略适配")

            if content_type in ["vlog", "education", "mixed"]:
                score += 0.15
                reasoning.append(f"{content_type}类内容，标准模式适用")

        elif strategy_name == "douyin_aggressive":
            # 激进模式：强化对抗效果
            if complexity_level < 0.5:
                score += 0.2
                reasoning.append("低复杂度视频，可承受更强处理")

            if risk_score > 0.5:
                score += 0.25
                reasoning.append("高风险场景，需要激进对抗")

            if content_type == "gameplay":
                score += 0.1
                reasoning.append("游戏类内容，可用激进策略")

        elif strategy_name == "douyin_extreme":
            # 极限模式：最大程度对抗
            if risk_score > 0.7:
                score += 0.3
                reasoning.append("极高风险，需要极限对抗策略")

            if complexity_level < 0.4:
                score += 0.15
                reasoning.append("低复杂度，可承受极限处理")

            if content_type in ["gameplay", "mixed"]:
                score += 0.1
                reasoning.append(f"{content_type}类内容，容忍度较高")

            # 音质敏感内容扣分
            if content_type in ["music", "talking_head"]:
                score -= 0.2
                reasoning.append("音质敏感内容，不推荐极限模式")

        # 平台特定调整
        platform_weights = self.platform_weights.get(platform, self.platform_weights["universal"])

        # 标准化评分
        score = max(0.0, min(1.0, score))

        return score, reasoning

    def select_optimal_strategy(self, video_info: Dict, audio_info: Dict,
                               platform: str = "douyin",
                               user_preference: Optional[Dict] = None) -> StrategyRecommendation:
        """选择最优策略

        Args:
            video_info: 视频信息
            audio_info: 音频信息
            platform: 目标平台
            user_preference: 用户偏好（可选）

        Returns:
            策略推荐结果
        """
        import random

        # 分析视频特征
        complexity = self.analyze_video_complexity(video_info)
        content_type = self.detect_content_type(video_info, audio_info)
        risk = self.assess_detection_risk(video_info, audio_info, platform)

        # 候选策略
        candidate_strategies = [
            "douyin_stealth",
            "douyin_standard",
            "douyin_aggressive",
            "douyin_extreme"
        ]

        # 计算每个策略的评分
        strategy_scores = {}
        strategy_reasoning = {}

        for strategy in candidate_strategies:
            score, reasoning = self.calculate_strategy_score(
                strategy, complexity, risk, content_type, platform
            )
            strategy_scores[strategy] = score
            strategy_reasoning[strategy] = reasoning

        # 应用用户偏好
        if user_preference:
            quality_priority = user_preference.get("quality_priority", 0.5)  # 0-1
            speed_priority = user_preference.get("speed_priority", 0.5)

            # 质量优先：增加隐蔽和标准模式的分数
            if quality_priority > 0.7:
                strategy_scores["douyin_stealth"] *= 1.2
                strategy_scores["douyin_standard"] *= 1.1

            # 速度优先：增加标准和激进模式的分数
            if speed_priority > 0.7:
                strategy_scores["douyin_standard"] *= 1.1
                strategy_scores["douyin_aggressive"] *= 1.15

        # 选择最高分策略
        best_strategy = max(strategy_scores.items(), key=lambda x: x[1])
        strategy_name = best_strategy[0]
        confidence = best_strategy[1]

        # 估算效果和质量
        effectiveness_map = {
            "douyin_stealth": 0.75,
            "douyin_standard": 0.85,
            "douyin_aggressive": 0.92,
            "douyin_extreme": 0.97
        }

        quality_retention_map = {
            "douyin_stealth": 0.98,
            "douyin_standard": 0.95,
            "douyin_aggressive": 0.90,
            "douyin_extreme": 0.83
        }

        processing_time_map = {
            "douyin_stealth": "中速",
            "douyin_standard": "中速",
            "douyin_aggressive": "较慢",
            "douyin_extreme": "慢"
        }

        return StrategyRecommendation(
            strategy_name=strategy_name,
            confidence_score=confidence,
            reasoning=strategy_reasoning[strategy_name],
            estimated_effectiveness=effectiveness_map[strategy_name],
            estimated_quality_retention=quality_retention_map[strategy_name],
            processing_time_estimate=processing_time_map[strategy_name],
            risk_level=risk["risk_level"]
        )

    def get_alternative_strategies(self, video_info: Dict, audio_info: Dict,
                                  platform: str = "douyin",
                                  count: int = 3) -> List[StrategyRecommendation]:
        """获取备选策略

        Args:
            video_info: 视频信息
            audio_info: 音频信息
            platform: 目标平台
            count: 返回数量

        Returns:
            备选策略列表
        """
        # 分析视频特征
        complexity = self.analyze_video_complexity(video_info)
        content_type = self.detect_content_type(video_info, audio_info)
        risk = self.assess_detection_risk(video_info, audio_info, platform)

        # 所有策略
        all_strategies = [
            "douyin_stealth",
            "douyin_standard",
            "douyin_aggressive",
            "douyin_extreme"
        ]

        # 计算评分并排序
        recommendations = []
        for strategy in all_strategies:
            score, reasoning = self.calculate_strategy_score(
                strategy, complexity, risk, content_type, platform
            )

            effectiveness_map = {
                "douyin_stealth": 0.75,
                "douyin_standard": 0.85,
                "douyin_aggressive": 0.92,
                "douyin_extreme": 0.97
            }

            quality_retention_map = {
                "douyin_stealth": 0.98,
                "douyin_standard": 0.95,
                "douyin_aggressive": 0.90,
                "douyin_extreme": 0.83
            }

            processing_time_map = {
                "douyin_stealth": "中速",
                "douyin_standard": "中速",
                "douyin_aggressive": "较慢",
                "douyin_extreme": "慢"
            }

            recommendations.append(StrategyRecommendation(
                strategy_name=strategy,
                confidence_score=score,
                reasoning=reasoning,
                estimated_effectiveness=effectiveness_map[strategy],
                estimated_quality_retention=quality_retention_map[strategy],
                processing_time_estimate=processing_time_map[strategy],
                risk_level=risk["risk_level"]
            ))

        # 按评分排序并返回前N个
        recommendations.sort(key=lambda x: x.confidence_score, reverse=True)
        return recommendations[:count]

    def generate_strategy_report(self, video_info: Dict, audio_info: Dict,
                                platform: str = "douyin") -> Dict:
        """生成完整的策略分析报告

        Args:
            video_info: 视频信息
            audio_info: 音频信息
            platform: 目标平台

        Returns:
            策略分析报告
        """
        # 获取最优策略
        optimal = self.select_optimal_strategy(video_info, audio_info, platform)

        # 获取备选策略
        alternatives = self.get_alternative_strategies(video_info, audio_info, platform, 3)

        # 视频特征分析
        complexity = self.analyze_video_complexity(video_info)
        content_type = self.detect_content_type(video_info, audio_info)
        risk = self.assess_detection_risk(video_info, audio_info, platform)

        return {
            "video_analysis": {
                "complexity": complexity,
                "content_type": content_type,
                "risk_assessment": risk
            },
            "optimal_strategy": asdict(optimal),
            "alternative_strategies": [asdict(alt) for alt in alternatives],
            "platform": platform,
            "recommendations": {
                "primary": optimal.strategy_name,
                "fallback": alternatives[1].strategy_name if len(alternatives) > 1 else None,
                "conservative": alternatives[-1].strategy_name if alternatives else None
            }
        }


def create_intelligent_selector() -> IntelligentStrategySelector:
    """创建智能策略选择器实例"""
    return IntelligentStrategySelector()


def quick_select_strategy(video_info: Dict, audio_info: Dict,
                         platform: str = "douyin") -> str:
    """快速选择策略（便捷函数）

    Args:
        video_info: 视频信息
        audio_info: 音频信息
        platform: 目标平台

    Returns:
        推荐的策略名称
    """
    selector = create_intelligent_selector()
    recommendation = selector.select_optimal_strategy(video_info, audio_info, platform)
    return recommendation.strategy_name
