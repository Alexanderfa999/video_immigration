#!/usr/bin/env python3
"""
视频处理测试脚本 - 实际处理测试视频
"""

import os
import sys
import time

# 添加app目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

print("=" * 80)
print("视频反查重系统 - 实际处理测试")
print("=" * 80)

# 测试视频路径
INPUT_VIDEO = "temp_uploads/1_edited.mp4"
OUTPUT_DIR = "temp_uploads"

if not os.path.exists(INPUT_VIDEO):
    print(f"\n❌ 错误: 测试视频不存在 - {INPUT_VIDEO}")
    sys.exit(1)

print(f"\n输入视频: {INPUT_VIDEO}")
print(f"输出目录: {OUTPUT_DIR}")
print(f"原始大小: {os.path.getsize(INPUT_VIDEO) / (1024*1024):.2f} MB")


# 测试模式列表
test_modes = [
    ("intelligent_auto", "智能自动模式"),
    ("stealth", "隐蔽增强模式"),
    ("standard", "标准增强模式"),
]


for mode_key, mode_name in test_modes:
    print("\n" + "=" * 80)
    print(f"测试: {mode_name} ({mode_key})")
    print("=" * 80)

    output_video = os.path.join(OUTPUT_DIR, f"output_{mode_key}.mp4")

    try:
        # 导入增强流水线
        from app.enhanced_pipeline import process_video_enhanced

        print(f"\n开始处理...")
        start_time = time.time()

        # 执行处理
        result = process_video_enhanced(
            input_path=INPUT_VIDEO,
            output_path=output_video,
            mode=mode_key,
            platform="douyin"
        )

        processing_time = time.time() - start_time

        # 显示结果
        if result['success']:
            output_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0

            print(f"\n✅ 处理成功!")
            print(f"  输出文件: {output_video}")
            print(f"  处理耗时: {processing_time:.2f} 秒")
            print(f"  输出大小: {output_size / (1024*1024):.2f} MB")

            # 显示处理信息
            if 'processing_config' in result:
                config = result['processing_config']
                print(f"\n  处理统计:")
                print(f"    视频滤镜数: {config.get('total_video_filters', 0)}")
                print(f"    音频滤镜数: {config.get('total_audio_filters', 0)}")

                techniques = config.get('techniques_applied', {})
                applied_count = sum(1 for v in techniques.values() if v)
                print(f"    应用技术数: {applied_count}/{len(techniques)}")

            # 显示效果评估
            if 'effectiveness_estimate' in result:
                eff = result['effectiveness_estimate']
                print(f"\n  效果评估:")
                print(f"    综合评分: {eff.get('overall_score', 0):.2%}")
                print(f"    时序逃避: {eff.get('temporal_evasion', 0):.2%}")
                print(f"    频谱逃避: {eff.get('spectral_evasion', 0):.2%}")
                print(f"    运动矢量: {eff.get('motion_vector_evasion', 0):.2%}")
                print(f"    视觉增强: {eff.get('visual_feature_evasion', 0):.2%}")
                print(f"    音频隐写: {eff.get('audio_steganography_evasion', 0):.2%}")

        else:
            print(f"\n❌ 处理失败")

    except Exception as e:
        print(f"\n❌ 处理过程发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

    print()


# 总结
print("=" * 80)
print("处理测试完成")
print("=" * 80)

print("\n生成的文件:")
for mode_key, mode_name in test_modes:
    output_video = os.path.join(OUTPUT_DIR, f"output_{mode_key}.mp4")
    if os.path.exists(output_video):
        size = os.path.getsize(output_video) / (1024*1024)
        print(f"  ✓ {output_video} ({size:.2f} MB)")
    else:
        print(f"  ✗ {output_video} (未生成)")

print("\n提示: 使用视频播放器查看处理后的视频效果")
