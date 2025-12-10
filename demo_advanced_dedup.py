#!/usr/bin/env python3
"""
高级视频去重系统演示脚本

展示针对抖音等大平台的多维特征对抗策略的完整功能。
"""

import os
import sys
import time
import json
from pathlib import Path

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.anti_detection_pipeline import (
    create_anti_detection_pipeline,
    process_video_for_douyin,
    analyze_and_recommend
)
from app.detection_validator import (
    create_detection_validator,
    validate_processing_pipeline
)


def print_header(title: str):
    """打印标题"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)


def print_section(title: str):
    """打印章节"""
    print(f"\n--- {title} ---")


def demo_video_analysis(video_path: str):
    """演示视频分析功能"""
    print_section("视频特征分析")

    try:
        result = analyze_and_recommend(video_path)

        basic_info = result["analysis"]["basic_info"]
        complexity = result["analysis"]["complexity_analysis"]
        risk = result["analysis"]["risk_assessment"]

        print(f"📹 视频信息:")
        print(f"   分辨率: {basic_info['width']}x{basic_info['height']}")
        print(f"   时长: {basic_info['duration']:.1f}秒")
        print(f"   帧率: {basic_info['fps']:.1f}fps")
        print(f"   码率: {basic_info['bitrate']//1000}kbps")
        print(f"   视频编码: {basic_info.get('video_codec', '未知')}")
        print(f"   音频编码: {basic_info.get('audio_codec', '未知')}")

        print(f"\n🔍 复杂度分析:")
        print(f"   分辨率复杂度: {complexity['resolution']}")
        print(f"   时长复杂度: {complexity['duration']}")
        print(f"   码率复杂度: {complexity['bitrate']}")
        print(f"   综合复杂度: {complexity['overall']}")

        print(f"\n⚠️  风险评估:")
        print(f"   风险级别: {risk['level']}")
        print(f"   风险评分: {risk['score']:.1f}")
        print(f"   风险因素: {', '.join(risk['factors'])}")

        print(f"\n🎯 推荐策略: {result['recommended_profile']}")

        return result

    except Exception as e:
        print(f"❌ 分析失败: {e}")
        return None


def demo_processing_strategies(video_path: str, output_dir: str):
    """演示不同处理策略"""
    print_section("处理策略演示")

    strategies = ["douyin_stealth", "douyin_standard", "douyin_aggressive", "douyin_extreme"]
    strategy_descriptions = {
        "douyin_stealth": "隐蔽模式 - 最小化变化，保持99%质量",
        "douyin_standard": "标准模式 - 平衡效果和质量，95-97%质量保持",
        "douyin_aggressive": "激进模式 - 强化对抗，88-94%质量保持",
        "douyin_extreme": "极限模式 - 最大程度反检测，80-87%质量保持"
    }

    results = {}
    os.makedirs(output_dir, exist_ok=True)

    for strategy in strategies:
        print(f"\n🎮 处理策略: {strategy}")
        print(f"   描述: {strategy_descriptions[strategy]}")

        output_path = os.path.join(output_dir, f"{strategy}_{os.path.basename(video_path)}")

        try:
            start_time = time.time()
            result = process_video_for_douyin(video_path, output_path, strategy.replace("douyin_", ""))
            processing_time = time.time() - start_time

            if result["success"]:
                effectiveness = result.get("effectiveness_estimate", {})
                print(f"   ✅ 处理成功 ({processing_time:.1f}秒)")
                print(f"   综合逃避评分: {effectiveness.get('overall_score', 0):.1f}")
                print(f"   时序逃避: {effectiveness.get('temporal_evasion', 0):.1f}")
                print(f"   频谱逃避: {effectiveness.get('spectral_evasion', 0):.1f}")
                print(f"   运动矢量: {effectiveness.get('motion_vector_evasion', 0):.1f}")
                print(f"   音频指纹: {effectiveness.get('audio_fingerprint_evasion', 0):.1f}")
                print(f"   关键帧: {effectiveness.get('keyframe_evasion', 0):.1f}")

                results[strategy] = {
                    "success": True,
                    "output_path": output_path,
                    "processing_time": processing_time,
                    "effectiveness": effectiveness
                }
            else:
                print(f"   ❌ 处理失败")
                results[strategy] = {"success": False}

        except Exception as e:
            print(f"   ❌ 处理异常: {e}")
            results[strategy] = {"success": False, "error": str(e)}

    return results


def demo_detection_validation(original_path: str, processing_results: dict):
    """演示检测算法验证"""
    print_section("检测算法验证")

    print("正在验证各种处理策略对抗检测算法的效果...\n")

    validation_results = {}

    for strategy, result in processing_results.items():
        if result.get("success") and "output_path" in result:
            print(f"🔬 验证策略: {strategy}")

            try:
                validation = validate_processing_pipeline(original_path, result["output_path"])

                summary = validation["summary"]
                print(f"   总测试数: {summary['total_tests']}")
                print(f"   成功逃避: {summary['successful_evasions']}")
                print(f"   成功率: {summary['success_rate']}")
                print(f"   平均相似度降低: {summary['average_similarity_reduction']}")

                # 显示详细结果
                for test_result in validation["detailed_results"]:
                    status = "✅" if test_result["success"] else "❌"
                    print(f"     {status} {test_result['test']}: {test_result['similarity_reduction']}")

                validation_results[strategy] = validation

            except Exception as e:
                print(f"   ❌ 验证失败: {e}")
                validation_results[strategy] = {"error": str(e)}

            print()

    return validation_results


def demo_pipeline_comparison():
    """演示流水线配置对比"""
    print_section("处理配置对比")

    pipeline = create_anti_detection_pipeline()
    profiles = pipeline.get_profile_comparison()

    for name, profile in profiles.items():
        print(f"\n📋 {name}:")
        print(f"   描述: {profile['description']}")
        print(f"   处理强度: {profile['processing_intensity']}")
        print(f"   推荐场景: {profile['recommended_use_case']}")
        print(f"   质量保持: {profile['expected_quality_retention']}")


def save_results(results: dict, output_file: str):
    """保存结果到JSON文件"""
    print_section("保存结果")

    try:
        # 确保结果可序列化
        serializable_results = json.loads(json.dumps(results, default=str))

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, ensure_ascii=False, indent=2)

        print(f"✅ 结果已保存到: {output_file}")

    except Exception as e:
        print(f"❌ 保存失败: {e}")


def main():
    """主演示函数"""
    print_header("高级视频去重系统 - 抖音多维特征对抗演示")

    # 检查是否有测试视频
    test_video = None
    for ext in ['.mp4', '.avi', '.mov']:
        for path in ['test_video' + ext, 'sample' + ext, '1_edited_processed.mp4']:
            if os.path.exists(path):
                test_video = path
                break
        if test_video:
            break

    if not test_video:
        print("\n❌ 未找到测试视频文件")
        print("请将测试视频放在当前目录下，支持格式: .mp4, .avi, .mov")
        print("或使用现有的 1_edited_processed.mp4 文件")
        return

    print(f"\n📁 使用测试视频: {test_video}")

    # 创建输出目录
    output_dir = "demo_outputs"
    results_file = os.path.join(output_dir, "demo_results.json")

    all_results = {}

    try:
        # 1. 视频分析演示
        print_header("1. 视频特征分析")
        analysis_result = demo_video_analysis(test_video)
        all_results["analysis"] = analysis_result

        # 2. 流水线配置对比
        print_header("2. 处理配置对比")
        demo_pipeline_comparison()

        # 3. 处理策略演示
        print_header("3. 处理策略演示")
        processing_results = demo_processing_strategies(test_video, output_dir)
        all_results["processing"] = processing_results

        # 4. 检测算法验证
        print_header("4. 检测算法验证")
        validation_results = demo_detection_validation(test_video, processing_results)
        all_results["validation"] = validation_results

        # 5. 保存结果
        print_header("5. 结果保存")
        save_results(all_results, results_file)

        # 6. 总结
        print_header("演示总结")
        print("🎯 演示内容:")
        print("   ✅ 视频特征分析和风险评估")
        print("   ✅ 多种处理策略对比")
        print("   ✅ 检测算法验证测试")
        print("   ✅ 完整结果保存")

        print(f"\n📊 处理结果:")
        successful_strategies = [k for k, v in processing_results.items() if v.get("success")]
        print(f"   成功处理策略: {len(successful_strategies)}/4")
        print(f"   输出文件位置: {output_dir}/")

        if validation_results:
            avg_success_rates = []
            for strategy, validation in validation_results.items():
                if "summary" in validation:
                    rate = float(validation["summary"]["success_rate"].rstrip("%"))
                    avg_success_rates.append(rate)

            if avg_success_rates:
                overall_avg = sum(avg_success_rates) / len(avg_success_rates)
                print(f"   平均检测逃避成功率: {overall_avg:.1f}%")

        print("\n🚀 系统功能:")
        print("   • 时序特征混淆 - 非线性时间变换和微观调整")
        print("   • 频谱特征逃避 - 音频指纹和频域变换")
        print("   • 运动矢量扰动 - 编码参数和运动估计干扰")
        print("   • 关键帧多样化 - 视觉特征和颜色空间变换")
        print("   • 综合反检测流水线 - 自适应策略选择")

        print("\n✨ 成功实现针对抖音等大平台的多维特征对抗策略！")

    except KeyboardInterrupt:
        print("\n\n⏹️  用户中断演示")

    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()