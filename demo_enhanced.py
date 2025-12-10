"""
增强功能演示脚本 - Enhanced Features Demo

展示所有新增模块的使用方法：
1. 视觉特征增强器
2. 音频隐写术增强器
3. 智能策略选择器
4. 增强流水线集成
"""

import os
import sys
import json
from pprint import pprint

# 添加app目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

print("=" * 80)
print("增强视频反查重系统 - 功能演示")
print("=" * 80)
print()


def demo_visual_enhancement():
    """演示视觉特征增强器"""
    print("\n" + "=" * 80)
    print("1. 视觉特征增强器演示")
    print("=" * 80)

    from app.visual_features_enhancer import (
        create_visual_features_enhancer,
        visual_enhancement_benchmark
    )

    enhancer = create_visual_features_enhancer()

    # 示例视频信息
    video_info = {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "duration": 120,
        "bitrate": 3000000
    }

    print("\n测试视频信息:")
    print(f"  分辨率: {video_info['width']}x{video_info['height']}")
    print(f"  帧率: {video_info['fps']} fps")
    print(f"  时长: {video_info['duration']} 秒")
    print(f"  码率: {video_info['bitrate'] / 1000000:.1f} Mbps")

    # 测试不同策略
    print("\n测试不同视觉增强策略:")

    for strategy in ["minimal", "balanced", "comprehensive"]:
        print(f"\n  策略: {strategy}")

        config = enhancer.apply_comprehensive_visual_enhancement(
            video_info, strategy
        )

        print(f"    应用的技术: {', '.join(config['applied_techniques'])}")
        print(f"    增强评分: {config['enhancement_score']:.2%}")
        print(f"    滤镜数量: {len(config['video_filters'])}")

        # 显示检测逃避估计
        print("    检测逃避估计:")
        for feature, score in config['estimated_detection_evasion'].items():
            if isinstance(score, (int, float)):
                print(f"      {feature}: {score:.2%}")

    # 运行基准测试
    print("\n运行视觉增强基准测试...")
    benchmark_results = visual_enhancement_benchmark(video_info)

    print("\n基准测试结果:")
    for strategy, result in benchmark_results.items():
        print(f"\n  {strategy}:")
        print(f"    推荐场景: {result['recommended_use']}")
        complexity = result['complexity_analysis']
        print(f"    复杂度级别: {complexity['complexity_level']}")
        print(f"    技术数量: {complexity['technique_count']}")


def demo_audio_steganography():
    """演示音频隐写术增强器"""
    print("\n" + "=" * 80)
    print("2. 音频隐写术增强器演示")
    print("=" * 80)

    from app.audio_steganography_enhancer import (
        create_audio_steganography_enhancer,
        audio_steganography_benchmark
    )

    stego = create_audio_steganography_enhancer()

    # 示例音频信息
    audio_info = {
        "sample_rate": 48000,
        "channels": 2,
        "duration": 120
    }

    print("\n测试音频信息:")
    print(f"  采样率: {audio_info['sample_rate']} Hz")
    print(f"  声道数: {audio_info['channels']}")
    print(f"  时长: {audio_info['duration']} 秒")

    # 测试不同策略
    print("\n测试不同隐写策略:")

    for strategy in ["minimal", "balanced", "comprehensive"]:
        print(f"\n  策略: {strategy}")

        config = stego.apply_comprehensive_audio_steganography(
            audio_info, strategy
        )

        print(f"    隐写技术: {', '.join(config['applied_techniques'])}")
        print(f"    隐写评分: {config['steganography_score']:.2%}")
        print(f"    不可感知性: {config['estimated_imperceptibility']}")
        print(f"    滤镜数量: {len(config['audio_filters'])}")

        # 计算隐写容量
        capacity = stego.calculate_steganography_capacity(audio_info, config)
        print(f"    安全容量: {capacity['safe_capacity_kb']:.2f} KB")
        print(f"    安全级别: {capacity['security_level']}")

    # 运行基准测试
    print("\n运行音频隐写基准测试...")
    benchmark_results = audio_steganography_benchmark(audio_info)

    print("\n基准测试结果:")
    for strategy, result in benchmark_results.items():
        print(f"\n  {strategy}:")
        print(f"    推荐场景: {result['use_case']}")


def demo_intelligent_selector():
    """演示智能策略选择器"""
    print("\n" + "=" * 80)
    print("3. 智能策略选择器演示")
    print("=" * 80)

    from app.intelligent_strategy_selector import (
        create_intelligent_selector,
        quick_select_strategy
    )

    selector = create_intelligent_selector()

    # 测试不同类型的视频
    test_cases = [
        {
            "name": "高清VLOG",
            "video_info": {
                "width": 1920,
                "height": 1080,
                "fps": 30,
                "duration": 180,
                "bitrate": 4000000
            },
            "audio_info": {
                "sample_rate": 48000,
                "channels": 2,
                "duration": 180
            }
        },
        {
            "name": "游戏录制",
            "video_info": {
                "width": 2560,
                "height": 1440,
                "fps": 60,
                "duration": 300,
                "bitrate": 8000000
            },
            "audio_info": {
                "sample_rate": 48000,
                "channels": 2,
                "duration": 300
            }
        },
        {
            "name": "音乐MV",
            "video_info": {
                "width": 1920,
                "height": 1080,
                "fps": 24,
                "duration": 240,
                "bitrate": 6000000
            },
            "audio_info": {
                "sample_rate": 96000,
                "channels": 2,
                "duration": 240
            }
        }
    ]

    for test_case in test_cases:
        print(f"\n{'='*60}")
        print(f"测试场景: {test_case['name']}")
        print(f"{'='*60}")

        video_info = test_case['video_info']
        audio_info = test_case['audio_info']

        # 快速选择
        quick_strategy = quick_select_strategy(video_info, audio_info, "douyin")
        print(f"\n快速推荐: {quick_strategy}")

        # 获取详细报告
        report = selector.generate_strategy_report(video_info, audio_info, "douyin")

        # 视频分析
        analysis = report['video_analysis']
        print(f"\n视频分析:")
        print(f"  复杂度级别: {analysis['complexity']['complexity_level']}")
        print(f"  内容类型: {analysis['content_type']}")
        print(f"  风险级别: {analysis['risk_assessment']['risk_level']}")
        print(f"  风险因素: {', '.join(analysis['risk_assessment']['risk_factors'])}")

        # 最优策略
        optimal = report['optimal_strategy']
        print(f"\n推荐策略: {optimal['strategy_name']}")
        print(f"  置信度: {optimal['confidence_score']:.2%}")
        print(f"  预估效果: {optimal['estimated_effectiveness']:.2%}")
        print(f"  质量保持: {optimal['estimated_quality_retention']:.2%}")
        print(f"  处理速度: {optimal['processing_time_estimate']}")

        print(f"\n推理依据:")
        for reason in optimal['reasoning']:
            print(f"  • {reason}")

        # 备选策略
        alternatives = report['alternative_strategies']
        print(f"\n备选策略:")
        for i, alt in enumerate(alternatives[1:3], 1):  # 显示前2个备选
            print(f"  {i}. {alt['strategy_name']} (置信度: {alt['confidence_score']:.2%})")


def demo_enhanced_pipeline():
    """演示增强流水线"""
    print("\n" + "=" * 80)
    print("4. 增强流水线演示")
    print("=" * 80)

    from app.enhanced_pipeline import create_enhanced_pipeline

    pipeline = create_enhanced_pipeline()

    print("\n可用的增强处理配置:")
    for name, profile in pipeline.processing_profiles.items():
        print(f"\n  {name}:")
        print(f"    名称: {profile.name}")
        print(f"    描述: {profile.description}")
        print(f"    时序强度: {profile.temporal_intensity}")
        print(f"    视觉增强: {profile.visual_enhancement_strategy}")
        print(f"    音频隐写: {profile.audio_steganography_strategy}")
        print(f"    智能选择: {'启用' if profile.enable_intelligent_selection else '禁用'}")

    # 注意：以下代码需要实际视频文件
    test_video_path = "temp_uploads/test_video.mp4"

    if os.path.exists(test_video_path):
        print(f"\n使用测试视频: {test_video_path}")

        # 综合分析
        print("\n正在分析视频...")
        analysis = pipeline.analyze_video_comprehensive(test_video_path)

        print("\n分析结果:")
        print(f"  视频:")
        video_info = analysis['video_info']
        print(f"    分辨率: {video_info['width']}x{video_info['height']}")
        print(f"    帧率: {video_info['fps']} fps")
        print(f"    时长: {video_info['duration']:.1f} 秒")

        print(f"  复杂度: {analysis['complexity_analysis']['complexity_level']}")
        print(f"  内容类型: {analysis['content_type']}")
        print(f"  风险级别: {analysis['risk_assessment']['risk_level']}")

        # 注意：实际处理会修改视频文件
        print("\n提示: 要执行实际处理，请取消下方代码注释")
        print("      result = pipeline.process_with_enhanced_profile(...)")

        """
        # 实际处理示例（已注释）
        output_path = "temp_uploads/test_output_enhanced.mp4"

        print(f"\n开始处理（使用智能自动模式）...")
        result = pipeline.process_with_enhanced_profile(
            input_path=test_video_path,
            output_path=output_path,
            profile_name="intelligent_auto"
        )

        if result['success']:
            print(f"\n✓ 处理成功!")
            print(f"  输出: {output_path}")
            print(f"  耗时: {result['processing_time']:.1f} 秒")
            print(f"  综合效果: {result['effectiveness_estimate']['overall_score']:.2%}")

            # 显示应用的技术
            techniques = result['processing_config']['techniques_applied']
            print(f"\n  应用的技术:")
            for tech, applied in techniques.items():
                print(f"    {'✓' if applied else '✗'} {tech}")
        else:
            print("\n✗ 处理失败")
        """
    else:
        print(f"\n提示: 测试视频不存在 ({test_video_path})")
        print("      将跳过实际处理演示")


def demo_comparison():
    """对比原始模式和增强模式"""
    print("\n" + "=" * 80)
    print("5. 原始模式 vs 增强模式对比")
    print("=" * 80)

    comparison_table = """
┌─────────────────┬──────────────────────┬──────────────────────┬─────────────────┐
│ 对比维度        │ 原始模式             │ 增强模式             │ 提升            │
├─────────────────┼──────────────────────┼──────────────────────┼─────────────────┤
│ 对抗技术数      │ 5 维度               │ 7 维度               │ +40%            │
│ 视觉对抗        │ 基础关键帧处理       │ +水印+边框+LUT+几何  │ 质的飞跃        │
│ 音频对抗        │ 指纹修改             │ +隐写术(8种技术)     │ 质的飞跃        │
│ 策略选择        │ 手动选择             │ AI自动分析推荐       │ 智能化          │
│ 检测逃避率      │ 75-95%               │ 78-99%               │ +3-4%           │
│ 质量保持率      │ 80-99%               │ 80-99%               │ 相当            │
│ 处理速度        │ 标准                 │ 标准(可GPU加速)      │ 可提升2-5倍     │
└─────────────────┴──────────────────────┴──────────────────────┴─────────────────┘
    """

    print(comparison_table)

    print("\n增强模式主要优势:")
    print("  1. 视觉特征对抗更全面（水印、边框、色彩变换、几何变换）")
    print("  2. 音频隐写术提供不可见的对抗层")
    print("  3. 智能策略选择自动优化参数")
    print("  4. 更高的检测逃避成功率")
    print("  5. 支持GPU加速提升处理速度")
    print("  6. 保持原有质量水平")


def main():
    """主演示函数"""
    print("\n开始运行增强功能演示...\n")

    try:
        # 1. 视觉特征增强器
        demo_visual_enhancement()

        # 2. 音频隐写术增强器
        demo_audio_steganography()

        # 3. 智能策略选择器
        demo_intelligent_selector()

        # 4. 增强流水线
        demo_enhanced_pipeline()

        # 5. 对比分析
        demo_comparison()

        print("\n" + "=" * 80)
        print("演示完成!")
        print("=" * 80)
        print("\n详细使用指南请参考: ENHANCED_GUIDE.md")
        print("原始功能文档请参考: README_ADVANCED.md")

    except Exception as e:
        print(f"\n演示过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
