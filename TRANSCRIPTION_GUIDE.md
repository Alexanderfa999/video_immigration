# 视频音频转录功能指南

## 🎯 功能概述

系统集成了音频转录和内容总结功能，可以：

1. **音频提取** - 从视频中提取音频
2. **语音识别** - 使用Whisper模型转文字
3. **字幕生成** - 导出SRT/VTT字幕文件
4. **内容总结** - AI生成视频内容摘要（可选）

---

## 📦 安装依赖

### 方式1：使用requirements.txt

```bash
pip install -r requirements.txt
```

### 方式2：手动安装核心依赖

```bash
# 必需：Whisper语音识别
pip install openai-whisper

# 必需：FFmpeg Python绑定
pip install ffmpeg-python

# 可选：AI总结功能
pip install openai
```

### 方式3：Docker部署（推荐）

所有依赖已包含在Docker镜像中：

```bash
docker-compose up -d
```

---

## 🚀 快速开始

### 1. 命令行使用

```bash
# 基本用法
python app/audio_transcription.py video.mp4

# 指定输出目录
python app/audio_transcription.py video.mp4 -o ./output

# 使用更大的模型（更准确但更慢）
python app/audio_transcription.py video.mp4 -m medium

# 指定语言
python app/audio_transcription.py video.mp4 -l en

# 禁用AI总结
python app/audio_transcription.py video.mp4 --no-summary
```

### 2. API使用

#### 纯转录

```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@video.mp4" \
  -F "whisper_model=base" \
  -F "language=zh" \
  -F "enable_summary=true"
```

响应：

```json
{
  "code": 200,
  "task_id": "abc-123",
  "msg": "Transcription task started"
}
```

#### 视频处理 + 转录（一键完成）

```bash
curl -X POST "http://localhost:8000/process_with_transcription" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard" \
  -F "enable_transcription=true" \
  -F "whisper_model=base"
```

#### 查询转录状态

```bash
curl "http://localhost:8000/transcription_status/abc-123"
```

响应：

```json
{
  "status": "done",
  "result": {
    "success": true,
    "transcription": {
      "text": "转录的完整文本...",
      "language": "zh",
      "word_count": 1234,
      "segment_count": 56
    },
    "summary": {
      "brief": "视频简要摘要",
      "detailed": "详细摘要内容",
      "key_points": ["关键点1", "关键点2"],
      "tags": ["标签1", "标签2"]
    },
    "files": {
      "txt": "/static/abc-123_transcript.txt",
      "srt": "/static/abc-123_subtitle.srt",
      "json": "/static/abc-123_data.json"
    }
  }
}
```

### 3. Python代码使用

```python
from app.audio_transcription import VideoTranscriptionPipeline

# 创建流水线
pipeline = VideoTranscriptionPipeline(
    whisper_model="base",  # tiny/base/small/medium/large
    language="zh",         # zh/en
    enable_summary=True    # 启用AI总结
)

# 处理视频
result = pipeline.process(
    "video.mp4",
    "./output",
    export_formats=['txt', 'srt', 'vtt', 'json']
)

# 查看结果
if result['success']:
    print(f"文字: {result['transcription']['text']}")
    print(f"摘要: {result['summary']['brief']}")
    print(f"文件: {result['files']}")
```

---

## 🔧 Whisper模型说明

| 模型 | 大小 | 内存需求 | 速度 | 精度 | 适用场景 |
|------|------|---------|------|------|---------|
| **tiny** | 39M | ~1GB | ⚡⚡⚡⚡⚡ | ⭐⭐ | 快速测试 |
| **base** | 74M | ~1GB | ⚡⚡⚡⚡ | ⭐⭐⭐ | **推荐默认** |
| **small** | 244M | ~2GB | ⚡⚡⚡ | ⭐⭐⭐⭐ | 较高质量 |
| **medium** | 769M | ~5GB | ⚡⚡ | ⭐⭐⭐⭐⭐ | 高质量 |
| **large** | 1550M | ~10GB | ⚡ | ⭐⭐⭐⭐⭐ | 最高精度 |

**首次使用**会自动下载模型，base模型约74MB。

---

## 📄 输出格式

### 1. TXT - 纯文本

```
这是转录的完整文本内容，没有时间轴信息。
适合用于全文搜索、内容分析等场景。
```

### 2. SRT - 字幕文件

```srt
1
00:00:00,000 --> 00:00:03,500
这是第一句话

2
00:00:03,500 --> 00:00:07,200
这是第二句话
```

### 3. VTT - WebVTT字幕

```vtt
WEBVTT

00:00:00.000 --> 00:00:03.500
这是第一句话

00:00:03.500 --> 00:00:07.200
这是第二句话
```

### 4. JSON - 结构化数据

```json
{
  "full_text": "完整文本...",
  "language": "zh",
  "duration": 12.34,
  "word_count": 567,
  "segments": [
    {
      "start": 0.0,
      "end": 3.5,
      "text": "这是第一句话",
      "confidence": 0.95
    }
  ]
}
```

---

## 🎯 使用场景

### 场景1：视频字幕生成

```bash
# 生成双语字幕
python app/audio_transcription.py video.mp4 -f srt vtt

# 输出:
# - video_subtitle.srt (通用字幕)
# - video_subtitle.vtt (Web字幕)
```

### 场景2：视频内容分析

```python
from app.audio_transcription import VideoTranscriptionPipeline

pipeline = VideoTranscriptionPipeline(
    whisper_model="medium",
    enable_summary=True
)

result = pipeline.process("video.mp4", "./output")

# 获取关键信息
print(f"主题: {result['summary']['brief']}")
print(f"关键点: {result['summary']['key_points']}")
print(f"标签: {result['summary']['tags']}")
print(f"情感: {result['summary']['sentiment']}")
```

### 场景3：批量处理视频

```python
import os
from app.audio_transcription import VideoTranscriptionPipeline

pipeline = VideoTranscriptionPipeline()

video_dir = "./videos"
output_dir = "./transcriptions"

for video_file in os.listdir(video_dir):
    if video_file.endswith('.mp4'):
        video_path = os.path.join(video_dir, video_file)
        result = pipeline.process(video_path, output_dir)
        print(f"✅ {video_file}: {result['transcription']['word_count']}字")
```

### 场景4：视频去重 + 转录一键完成

```bash
# API调用
curl -X POST "http://localhost:8000/process_with_transcription" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard" \
  -F "enable_transcription=true"

# 返回:
# - 去重后的视频
# - 转录文本
# - 字幕文件
# - AI摘要
```

---

## 🔐 AI总结配置（可选）

如果需要使用AI生成摘要，需要配置OpenAI API：

### 1. 设置环境变量

```bash
export OPENAI_API_KEY="sk-your-api-key"
```

### 2. 或在代码中设置

```python
from app.audio_transcription import ContentSummarizer

summarizer = ContentSummarizer(api_key="sk-your-api-key")
summary = summarizer.summarize(text)
```

### 3. 不使用AI总结

如果没有API密钥，系统会自动使用本地简单总结：

- 简要摘要：前100字
- 关键词：基于词频提取

---

## 🧪 测试

```bash
# 运行测试脚本
python test_transcription.py temp_uploads/1_edited.mp4

# 预期输出:
# - 转录结果
# - 生成的文件列表
# - 文本预览
```

---

## ⚡ 性能优化

### 1. 模型选择

- **快速测试**: tiny/base
- **生产环境**: small/medium
- **最高质量**: large

### 2. 并发处理

通过Celery实现异步处理：

```python
# 在tasks.py中已集成
from app.tasks import transcribe_video_task

# 异步执行
transcribe_video_task.delay(task_id, video_path)
```

### 3. GPU加速

如果有NVIDIA GPU：

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

Whisper会自动使用GPU，速度提升5-10倍。

---

## 📊 处理时间参考

| 视频时长 | 模型 | CPU处理时间 | GPU处理时间 |
|---------|------|-----------|-----------|
| 1分钟 | base | ~30秒 | ~5秒 |
| 5分钟 | base | ~2.5分钟 | ~25秒 |
| 10分钟 | base | ~5分钟 | ~50秒 |
| 1分钟 | medium | ~1.5分钟 | ~10秒 |
| 5分钟 | medium | ~7.5分钟 | ~50秒 |

*基于 Intel i7-10700K CPU 和 NVIDIA RTX 3080 GPU*

---

## 🐛 常见问题

### Q1: Whisper模型下载慢

**A**: 使用国内镜像或手动下载：

```bash
# 手动下载模型
mkdir -p ~/.cache/whisper
cd ~/.cache/whisper
wget https://openaipublic.azureedge.net/main/whisper/models/base.pt
```

### Q2: 内存不足

**A**: 使用更小的模型：

```python
pipeline = VideoTranscriptionPipeline(whisper_model="tiny")
```

### Q3: 转录准确率低

**A**: 
1. 使用更大的模型 (medium/large)
2. 确保音频质量良好
3. 检查语言设置是否正确

### Q4: FFmpeg错误

**A**: 确保FFmpeg已安装：

```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt install ffmpeg

# CentOS
sudo yum install ffmpeg
```

---

## 📚 API文档

完整API文档访问: `http://localhost:8000/docs`

---

## 🎉 完整工作流示例

```bash
# 1. 上传视频，同时进行去重和转录
curl -X POST "http://localhost:8000/process_with_transcription" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard" \
  -F "enable_transcription=true" \
  -F "whisper_model=base"

# 返回任务ID
# {"task_id": "abc-123", ...}

# 2. 查询状态
curl "http://localhost:8000/status/abc-123"

# 3. 下载结果
curl -O "http://localhost:8000/static/abc-123_out.mp4"
curl -O "http://localhost:8000/static/abc-123_transcription/abc-123_transcript.txt"
curl -O "http://localhost:8000/static/abc-123_transcription/abc-123_subtitle.srt"
```

**结果**：
- ✅ 去重后的视频
- ✅ 转录文本
- ✅ 字幕文件
- ✅ AI摘要

---

**集成完成！** 🎉
