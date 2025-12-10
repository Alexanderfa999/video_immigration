#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频转录功能测试脚本
"""

import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from app.audio_transcription import VideoTranscriptionPipeline


def test_transcription(video_path: str):
    """
    测试视频转录功能
    
    Args:
        video_path: 视频文件路径
    """
    print("=" * 80)
    print("视频音频转录测试")
    print("=" * 80)
    
    # 检查文件是否存在
    if not os.path.exists(video_path):
        print(f"错误: 视频文件不存在: {video_path}")
        return
    
    print(f"\n输入视频: {video_path}")
    print(f"文件大小: {os.path.getsize(video_path) / (1024*1024):.2f} MB")
    
    # 创建输出目录
    output_dir = os.path.join(os.path.dirname(video_path), "transcription_test")
    os.makedirs(output_dir, exist_ok=True)
    print(f"输出目录: {output_dir}")
    
    # 创建转录流水线
    print("\n初始化转录流水线...")
    print("模型: base (适合快速测试)")
    print("语言: zh (中文)")
    print("AI总结: 禁用 (避免需要OpenAI API)")
    
    pipeline = VideoTranscriptionPipeline(
        whisper_model="base",  # 使用base模型平衡速度和精度
        language="zh",
        enable_summary=False  # 禁用AI总结以避免API依赖
    )
    
    # 处理视频
    print("\n开始处理...")
    print("-" * 80)
    
    result = pipeline.process(
        video_path,
        output_dir,
        export_formats=['txt', 'srt', 'json']
    )
    
    print("-" * 80)
    
    # 显示结果
    if result['success']:
        print("\n✅ 处理成功！")
        print("\n转录结果:")
        print(f"  语言: {result['transcription']['language']}")
        print(f"  字数: {result['transcription']['word_count']}")
        print(f"  片段数: {result['transcription']['segment_count']}")
        print(f"  处理耗时: {result['transcription']['duration']:.2f}秒")
        
        print("\n生成的文件:")
        for fmt, path in result['files'].items():
            size = os.path.getsize(path)
            print(f"  {fmt.upper()}: {path} ({size} bytes)")
        
        print("\n转录文本预览 (前200字):")
        print("-" * 80)
        text = result['transcription']['text']
        preview = text[:200] + "..." if len(text) > 200 else text
        print(preview)
        print("-" * 80)
        
        if result.get('summary'):
            print("\n内容摘要:")
            print(f"  简要: {result['summary']['brief']}")
            print(f"  标签: {', '.join(result['summary']['tags'])}")
        
    else:
        print(f"\n❌ 处理失败: {result.get('error', '未知错误')}")
    
    print("\n" + "=" * 80)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='测试视频音频转录功能')
    parser.add_argument('video', help='视频文件路径')
    
    args = parser.parse_args()
    
    test_transcription(args.video)


if __name__ == '__main__':
    main()
