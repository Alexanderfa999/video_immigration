#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频转录和内容总结模块
支持从视频中提取音频、语音识别转文字、AI总结
"""

import os
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import time


@dataclass
class TranscriptionSegment:
    """转录片段"""
    start: float
    end: float
    text: str
    confidence: float = 1.0


@dataclass
class TranscriptionResult:
    """转录结果"""
    full_text: str
    segments: List[TranscriptionSegment]
    language: str
    duration: float
    word_count: int


@dataclass
class SummaryResult:
    """内容总结结果"""
    brief_summary: str
    detailed_summary: str
    key_points: List[str]
    tags: List[str]
    sentiment: str


class AudioTranscriber:
    """
    音频转录器
    
    功能:
    1. 从视频提取音频
    2. 语音识别转文字
    3. 生成字幕文件 (SRT/VTT)
    4. AI内容总结
    """
    
    def __init__(self, whisper_model: str = "base", language: str = "zh"):
        """
        初始化转录器
        
        Args:
            whisper_model: Whisper模型大小 (tiny/base/small/medium/large)
            language: 语言代码 (zh/en)
        """
        self.whisper_model = whisper_model
        self.language = language
        self.whisper = None
        
    def _init_whisper(self):
        """延迟初始化Whisper模型"""
        if self.whisper is None:
            try:
                import whisper
                print(f"加载Whisper模型: {self.whisper_model}")
                self.whisper = whisper.load_model(self.whisper_model)
                print("Whisper模型加载完成")
            except ImportError:
                print("警告: openai-whisper未安装，转录功能不可用")
                print("安装命令: pip install openai-whisper")
                return False
            except Exception as e:
                print(f"Whisper模型加载失败: {e}")
                return False
        return True
    
    def extract_audio(self, video_path: str, audio_path: str) -> bool:
        """
        从视频中提取音频
        
        Args:
            video_path: 视频文件路径
            audio_path: 输出音频文件路径
            
        Returns:
            是否成功
        """
        try:
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-vn',  # 不处理视频
                '-acodec', 'pcm_s16le',  # PCM格式
                '-ar', '16000',  # 采样率16kHz
                '-ac', '1',  # 单声道
                '-y',  # 覆盖输出文件
                audio_path
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=300
            )
            
            if result.returncode == 0 and os.path.exists(audio_path):
                print(f"音频提取成功: {audio_path}")
                return True
            else:
                print(f"音频提取失败: {result.stderr.decode()}")
                return False
                
        except Exception as e:
            print(f"提取音频时出错: {e}")
            return False
    
    def transcribe_audio(self, audio_path: str) -> Optional[TranscriptionResult]:
        """
        转录音频为文字
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            转录结果
        """
        if not self._init_whisper():
            return None
            
        try:
            print(f"开始转录音频: {audio_path}")
            start_time = time.time()
            
            # 使用Whisper进行转录
            result = self.whisper.transcribe(
                audio_path,
                language=self.language,
                verbose=False,
                task="transcribe"
            )
            
            duration = time.time() - start_time
            
            # 提取片段信息
            segments = []
            for seg in result.get('segments', []):
                segments.append(TranscriptionSegment(
                    start=seg['start'],
                    end=seg['end'],
                    text=seg['text'].strip(),
                    confidence=seg.get('avg_logprob', 1.0)
                ))
            
            # 构建完整文本
            full_text = result.get('text', '').strip()
            
            # 统计词数
            word_count = len(full_text) if self.language == 'zh' else len(full_text.split())
            
            transcription = TranscriptionResult(
                full_text=full_text,
                segments=segments,
                language=result.get('language', self.language),
                duration=duration,
                word_count=word_count
            )
            
            print(f"转录完成: {word_count}字, 耗时{duration:.2f}秒")
            return transcription
            
        except Exception as e:
            print(f"转录失败: {e}")
            return None
    
    def transcribe_video(self, video_path: str) -> Optional[TranscriptionResult]:
        """
        直接转录视频（自动提取音频）
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            转录结果
        """
        # 创建临时音频文件
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            audio_path = tmp.name
        
        try:
            # 提取音频
            if not self.extract_audio(video_path, audio_path):
                return None
            
            # 转录音频
            result = self.transcribe_audio(audio_path)
            
            return result
            
        finally:
            # 清理临时文件
            if os.path.exists(audio_path):
                os.remove(audio_path)
    
    def export_srt(self, transcription: TranscriptionResult, output_path: str):
        """
        导出SRT字幕文件
        
        Args:
            transcription: 转录结果
            output_path: 输出文件路径
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, seg in enumerate(transcription.segments, 1):
                # 序号
                f.write(f"{i}\n")
                
                # 时间轴
                start = self._format_timestamp(seg.start)
                end = self._format_timestamp(seg.end)
                f.write(f"{start} --> {end}\n")
                
                # 文本
                f.write(f"{seg.text}\n\n")
        
        print(f"SRT字幕已保存: {output_path}")
    
    def export_vtt(self, transcription: TranscriptionResult, output_path: str):
        """
        导出VTT字幕文件
        
        Args:
            transcription: 转录结果
            output_path: 输出文件路径
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            
            for seg in transcription.segments:
                # 时间轴
                start = self._format_timestamp(seg.start, vtt=True)
                end = self._format_timestamp(seg.end, vtt=True)
                f.write(f"{start} --> {end}\n")
                
                # 文本
                f.write(f"{seg.text}\n\n")
        
        print(f"VTT字幕已保存: {output_path}")
    
    def export_txt(self, transcription: TranscriptionResult, output_path: str):
        """
        导出纯文本文件
        
        Args:
            transcription: 转录结果
            output_path: 输出文件路径
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(transcription.full_text)
        
        print(f"文本已保存: {output_path}")
    
    def export_json(self, transcription: TranscriptionResult, output_path: str):
        """
        导出JSON格式（包含时间轴信息）
        
        Args:
            transcription: 转录结果
            output_path: 输出文件路径
        """
        data = {
            'full_text': transcription.full_text,
            'language': transcription.language,
            'duration': transcription.duration,
            'word_count': transcription.word_count,
            'segments': [
                {
                    'start': seg.start,
                    'end': seg.end,
                    'text': seg.text,
                    'confidence': seg.confidence
                }
                for seg in transcription.segments
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"JSON数据已保存: {output_path}")
    
    @staticmethod
    def _format_timestamp(seconds: float, vtt: bool = False) -> str:
        """
        格式化时间戳
        
        Args:
            seconds: 秒数
            vtt: 是否为VTT格式
            
        Returns:
            格式化的时间戳
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        if vtt:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
        else:
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


class ContentSummarizer:
    """
    内容总结器
    
    使用AI生成视频内容摘要、关键点提取等
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        初始化总结器
        
        Args:
            api_key: OpenAI API密钥
            model: 使用的模型
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model
        self.client = None
    
    def _init_client(self):
        """延迟初始化OpenAI客户端"""
        if self.client is None and self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                return True
            except ImportError:
                print("警告: openai库未安装，AI总结功能不可用")
                print("安装命令: pip install openai")
                return False
            except Exception as e:
                print(f"OpenAI客户端初始化失败: {e}")
                return False
        return self.client is not None
    
    def summarize(self, text: str, style: str = "standard") -> Optional[SummaryResult]:
        """
        生成内容总结
        
        Args:
            text: 要总结的文本
            style: 总结风格 (brief/standard/detailed)
            
        Returns:
            总结结果
        """
        if not self._init_client():
            # 如果没有API，返回简单的本地总结
            return self._simple_summary(text)
        
        try:
            # 构建提示词
            prompts = {
                'brief': '请用1-2句话简要概括这段视频内容的核心主题。',
                'standard': '请总结这段视频内容的主要观点和关键信息。',
                'detailed': '请详细总结这段视频内容，包括主要观点、论据、结论等。'
            }
            
            prompt = f"""
分析以下视频转录文本，生成内容总结：

{text[:4000]}  # 限制长度避免超出token限制

请按以下JSON格式返回：
{{
    "brief_summary": "一句话摘要",
    "detailed_summary": "详细摘要（3-5句话）",
    "key_points": ["关键点1", "关键点2", "关键点3"],
    "tags": ["标签1", "标签2", "标签3"],
    "sentiment": "positive/neutral/negative"
}}
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的视频内容分析助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            result_text = response.choices[0].message.content
            result_data = json.loads(result_text)
            
            return SummaryResult(
                brief_summary=result_data.get('brief_summary', ''),
                detailed_summary=result_data.get('detailed_summary', ''),
                key_points=result_data.get('key_points', []),
                tags=result_data.get('tags', []),
                sentiment=result_data.get('sentiment', 'neutral')
            )
            
        except Exception as e:
            print(f"AI总结失败: {e}")
            return self._simple_summary(text)
    
    def _simple_summary(self, text: str) -> SummaryResult:
        """
        简单的本地总结（不使用AI）
        
        Args:
            text: 文本
            
        Returns:
            简单总结
        """
        # 简单截取前200字作为摘要
        brief = text[:100] + "..." if len(text) > 100 else text
        detailed = text[:500] + "..." if len(text) > 500 else text
        
        # 简单的关键词提取（基于词频）
        words = text.split()
        word_freq = {}
        for word in words:
            if len(word) > 2:  # 忽略短词
                word_freq[word] = word_freq.get(word, 0) + 1
        
        key_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        tags = [word for word, freq in key_words]
        
        return SummaryResult(
            brief_summary=brief,
            detailed_summary=detailed,
            key_points=[brief],
            tags=tags,
            sentiment="neutral"
        )


class VideoTranscriptionPipeline:
    """
    视频转录完整流水线
    
    整合音频提取、转录、总结功能
    """
    
    def __init__(
        self,
        whisper_model: str = "base",
        language: str = "zh",
        enable_summary: bool = True,
        openai_api_key: Optional[str] = None
    ):
        """
        初始化流水线
        
        Args:
            whisper_model: Whisper模型大小
            language: 语言
            enable_summary: 是否启用AI总结
            openai_api_key: OpenAI API密钥
        """
        self.transcriber = AudioTranscriber(whisper_model, language)
        self.summarizer = ContentSummarizer(openai_api_key) if enable_summary else None
    
    def process(
        self,
        video_path: str,
        output_dir: str,
        export_formats: List[str] = ['txt', 'srt', 'json']
    ) -> Dict:
        """
        处理视频：转录+总结+导出
        
        Args:
            video_path: 视频路径
            output_dir: 输出目录
            export_formats: 导出格式列表 (txt/srt/vtt/json)
            
        Returns:
            处理结果
        """
        result = {
            'success': False,
            'transcription': None,
            'summary': None,
            'files': {}
        }
        
        try:
            # 创建输出目录
            os.makedirs(output_dir, exist_ok=True)
            
            # 1. 转录视频
            print("=" * 60)
            print("开始转录视频...")
            transcription = self.transcriber.transcribe_video(video_path)
            
            if not transcription:
                result['error'] = '转录失败'
                return result
            
            result['transcription'] = {
                'text': transcription.full_text,
                'language': transcription.language,
                'duration': transcription.duration,
                'word_count': transcription.word_count,
                'segment_count': len(transcription.segments)
            }
            
            # 2. 导出文件
            base_name = Path(video_path).stem
            
            if 'txt' in export_formats:
                txt_path = os.path.join(output_dir, f"{base_name}_transcript.txt")
                self.transcriber.export_txt(transcription, txt_path)
                result['files']['txt'] = txt_path
            
            if 'srt' in export_formats:
                srt_path = os.path.join(output_dir, f"{base_name}_subtitle.srt")
                self.transcriber.export_srt(transcription, srt_path)
                result['files']['srt'] = srt_path
            
            if 'vtt' in export_formats:
                vtt_path = os.path.join(output_dir, f"{base_name}_subtitle.vtt")
                self.transcriber.export_vtt(transcription, vtt_path)
                result['files']['vtt'] = vtt_path
            
            if 'json' in export_formats:
                json_path = os.path.join(output_dir, f"{base_name}_data.json")
                self.transcriber.export_json(transcription, json_path)
                result['files']['json'] = json_path
            
            # 3. AI总结
            if self.summarizer:
                print("=" * 60)
                print("生成内容总结...")
                summary = self.summarizer.summarize(transcription.full_text)
                
                if summary:
                    result['summary'] = {
                        'brief': summary.brief_summary,
                        'detailed': summary.detailed_summary,
                        'key_points': summary.key_points,
                        'tags': summary.tags,
                        'sentiment': summary.sentiment
                    }
                    
                    # 保存总结到文件
                    summary_path = os.path.join(output_dir, f"{base_name}_summary.json")
                    with open(summary_path, 'w', encoding='utf-8') as f:
                        json.dump(result['summary'], f, ensure_ascii=False, indent=2)
                    result['files']['summary'] = summary_path
            
            result['success'] = True
            print("=" * 60)
            print("处理完成！")
            
        except Exception as e:
            result['error'] = str(e)
            print(f"处理失败: {e}")
        
        return result


# 命令行工具
def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='视频音频转录和内容总结工具')
    parser.add_argument('video', help='视频文件路径')
    parser.add_argument('-o', '--output', default='./output', help='输出目录')
    parser.add_argument('-m', '--model', default='base', help='Whisper模型 (tiny/base/small/medium/large)')
    parser.add_argument('-l', '--language', default='zh', help='语言代码 (zh/en)')
    parser.add_argument('-f', '--formats', nargs='+', default=['txt', 'srt', 'json'], help='导出格式')
    parser.add_argument('--no-summary', action='store_true', help='禁用AI总结')
    
    args = parser.parse_args()
    
    # 创建流水线
    pipeline = VideoTranscriptionPipeline(
        whisper_model=args.model,
        language=args.language,
        enable_summary=not args.no_summary
    )
    
    # 处理视频
    result = pipeline.process(
        args.video,
        args.output,
        args.formats
    )
    
    # 显示结果
    if result['success']:
        print("\n处理成功！")
        print(f"文字数: {result['transcription']['word_count']}")
        print(f"片段数: {result['transcription']['segment_count']}")
        print(f"\n生成的文件:")
        for fmt, path in result['files'].items():
            print(f"  {fmt}: {path}")
        
        if result.get('summary'):
            print(f"\n简要摘要: {result['summary']['brief']}")
    else:
        print(f"\n处理失败: {result.get('error', '未知错误')}")


if __name__ == '__main__':
    main()
