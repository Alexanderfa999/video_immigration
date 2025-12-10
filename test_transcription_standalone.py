#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频转录功能独立测试脚本（无需API依赖）
"""

import sys
import os
import subprocess
import json
import tempfile
from pathlib import Path
import time


def extract_audio(video_path, audio_path):
    """从视频提取音频"""
    cmd = [
        'ffmpeg',
        '-i', video_path,
        '-vn',
        '-acodec', 'pcm_s16le',
        '-ar', '16000',
        '-ac', '1',
        '-y',
        audio_path
    ]
    
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=300
    )
    
    return result.returncode == 0


def transcribe_audio(audio_path, model_name="base", language="zh"):
    """使用Whisper转录音频"""
    try:
        import whisper
        
        print(f"加载Whisper模型: {model_name}")
        model = whisper.load_model(model_name)
        
        print(f"开始转录音频...")
        start_time = time.time()
        
        result = model.transcribe(
            audio_path,
            language=language,
            verbose=False,
            task="transcribe"
        )
        
        duration = time.time() - start_time
        
        return {
            'success': True,
            'text': result.get('text', '').strip(),
            'segments': result.get('segments', []),
            'language': result.get('language', language),
            'duration': duration
        }
        
    except ImportError:
        return {
            'success': False,
            'error': 'openai-whisper未安装。请运行: pip install openai-whisper'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def export_srt(segments, output_path):
    """导出SRT字幕"""
    with open(output_path, 'w', encoding='utf-8') as f:
        for i, seg in enumerate(segments, 1):
            f.write(f"{i}\n")
            
            start = format_timestamp(seg['start'])
            end = format_timestamp(seg['end'])
            f.write(f"{start} --> {end}\n")
            
            f.write(f"{seg['text'].strip()}\n\n")


def export_txt(text, output_path):
    """导出纯文本"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text)


def export_json(result_data, output_path):
    """导出JSON"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)


def format_timestamp(seconds):
    """格式化时间戳为SRT格式"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def test_transcription(video_path):
    """测试视频转录"""
    print("=" * 80)
    print("视频音频转录测试（独立版本）")
    print("=" * 80)
    
    if not os.path.exists(video_path):
        print(f"错误: 视频文件不存在: {video_path}")
        return
    
    print(f"\n输入视频: {video_path}")
    file_size = os.path.getsize(video_path) / (1024*1024)
    print(f"文件大小: {file_size:.2f} MB")
    
    # 创建输出目录
    output_dir = os.path.join(os.path.dirname(video_path), "transcription_test")
    os.makedirs(output_dir, exist_ok=True)
    print(f"输出目录: {output_dir}")
    
    # 创建临时音频文件
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
        audio_path = tmp.name
    
    try:
        # 1. 提取音频
        print("\n" + "=" * 80)
        print("步骤1: 提取音频...")
        print("=" * 80)
        
        if not extract_audio(video_path, audio_path):
            print("❌ 音频提取失败")
            return
        
        audio_size = os.path.getsize(audio_path) / (1024*1024)
        print(f"✅ 音频提取成功: {audio_size:.2f} MB")
        
        # 2. 转录音频
        print("\n" + "=" * 80)
        print("步骤2: 语音识别转文字...")
        print("=" * 80)
        print("使用模型: base (平衡速度和精度)")
        print("识别语言: 自动检测")
        
        result = transcribe_audio(audio_path, model_name="base", language=None)
        
        if not result['success']:
            print(f"❌ 转录失败: {result.get('error')}")
            return
        
        print(f"✅ 转录成功!")
        print(f"   语言: {result['language']}")
        print(f"   耗时: {result['duration']:.2f}秒")
        print(f"   字数: {len(result['text'])}")
        print(f"   片段数: {len(result['segments'])}")
        
        # 3. 导出文件
        print("\n" + "=" * 80)
        print("步骤3: 导出文件...")
        print("=" * 80)
        
        base_name = Path(video_path).stem
        
        # TXT
        txt_path = os.path.join(output_dir, f"{base_name}_transcript.txt")
        export_txt(result['text'], txt_path)
        print(f"✅ TXT: {txt_path}")
        
        # SRT
        srt_path = os.path.join(output_dir, f"{base_name}_subtitle.srt")
        export_srt(result['segments'], srt_path)
        print(f"✅ SRT: {srt_path}")
        
        # JSON
        json_data = {
            'full_text': result['text'],
            'language': result['language'],
            'duration': result['duration'],
            'word_count': len(result['text']),
            'segment_count': len(result['segments']),
            'segments': [
                {
                    'start': seg['start'],
                    'end': seg['end'],
                    'text': seg['text'].strip()
                }
                for seg in result['segments']
            ]
        }
        json_path = os.path.join(output_dir, f"{base_name}_data.json")
        export_json(json_data, json_path)
        print(f"✅ JSON: {json_path}")
        
        # 4. 显示预览
        print("\n" + "=" * 80)
        print("转录文本预览 (前500字)")
        print("=" * 80)
        preview = result['text'][:500] + "..." if len(result['text']) > 500 else result['text']
        print(preview)
        print("=" * 80)
        
        print("\n✅ 测试完成！")
        print(f"\n生成的文件:")
        print(f"  📄 文本: {txt_path}")
        print(f"  📝 字幕: {srt_path}")
        print(f"  📊 数据: {json_path}")
        
    finally:
        # 清理临时文件
        if os.path.exists(audio_path):
            os.remove(audio_path)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python test_transcription_standalone.py <视频文件>")
        sys.exit(1)
    
    test_transcription(sys.argv[1])
