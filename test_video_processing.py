#!/usr/bin/env python3
"""
测试视频处理功能
"""
import os
import sys

# 设置环境变量
os.environ["BASE_DIR"] = "/Users/qq/Documents/视频搬运app"

from app.anti_detection_pipeline import create_anti_detection_pipeline

def test_video_processing():
    # 使用已上传的视频
    input_path = "temp_uploads/926c8d3c-c056-4d84-9ad3-65bae6125e01.mp4"
    output_path = "temp_uploads/test_output.mp4"

    print(f"输入文件: {input_path}")
    print(f"输出文件: {output_path}")
    print("="*60)

    try:
        # 创建处理流水线
        print("1. 创建反检测流水线...")
        pipeline = create_anti_detection_pipeline()

        # 使用标准模式处理
        print("2. 开始处理（使用 douyin_standard 策略）...")
        result = pipeline.process_with_profile(
            input_path=input_path,
            output_path=output_path,
            profile_name="douyin_standard"
        )

        print("="*60)
        if result["success"]:
            print("✅ 处理成功！")
            print(f"处理时间: {result['processing_time']:.2f} 秒")
            if "output_stats" in result:
                stats = result["output_stats"]
                print(f"输入大小: {stats.get('input_size_mb', 0):.2f} MB")
                print(f"输出大小: {stats.get('output_size_mb', 0):.2f} MB")
                print(f"大小变化: {stats.get('size_change_percent', 0):.2f}%")
        else:
            print("❌ 处理失败")

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(test_video_processing())
