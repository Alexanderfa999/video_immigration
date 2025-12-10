# API使用示例 - 音频转录功能

## 📋 目录

- [基础转录](#基础转录)
- [视频处理+转录](#视频处理转录)
- [批量处理](#批量处理)
- [完整工作流](#完整工作流)

---

## 基础转录

### 1. 上传视频进行转录

```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@video.mp4" \
  -F "whisper_model=base" \
  -F "language=zh" \
  -F "enable_summary=true"
```

**参数说明**：
- `file`: 视频文件
- `whisper_model`: 模型大小 (tiny/base/small/medium/large)
- `language`: 语言代码 (zh/en)
- `enable_summary`: 是否生成AI总结

**响应**：

```json
{
  "code": 200,
  "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "msg": "Transcription task started"
}
```

### 2. 查询转录状态

```bash
curl "http://localhost:8000/transcription_status/f47ac10b-58cc-4372-a567-0e02b2c3d479"
```

**响应（处理中）**：

```json
{
  "status": "transcribing",
  "meta": {
    "status": "正在转录音频为文字..."
  }
}
```

**响应（完成）**：

```json
{
  "status": "done",
  "result": {
    "success": true,
    "transcription": {
      "text": "这是转录的完整文本内容...",
      "language": "zh",
      "duration": 12.34,
      "word_count": 567,
      "segment_count": 34
    },
    "summary": {
      "brief": "视频主要讲述...",
      "detailed": "详细内容包括...",
      "key_points": [
        "关键点1",
        "关键点2",
        "关键点3"
      ],
      "tags": ["教育", "技术", "AI"],
      "sentiment": "positive"
    },
    "files": {
      "txt": "/static/f47ac10b_transcription/f47ac10b_transcript.txt",
      "srt": "/static/f47ac10b_transcription/f47ac10b_subtitle.srt",
      "json": "/static/f47ac10b_transcription/f47ac10b_data.json",
      "summary": "/static/f47ac10b_transcription/f47ac10b_summary.json"
    }
  }
}
```

### 3. 下载转录文件

```bash
# 下载文本
curl -O "http://localhost:8000/static/f47ac10b_transcription/f47ac10b_transcript.txt"

# 下载字幕
curl -O "http://localhost:8000/static/f47ac10b_transcription/f47ac10b_subtitle.srt"

# 下载JSON数据
curl -O "http://localhost:8000/static/f47ac10b_transcription/f47ac10b_data.json"
```

---

## 视频处理+转录

### 一键完成：去重 + 转录

```bash
curl -X POST "http://localhost:8000/process_with_transcription" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard" \
  -F "enable_transcription=true" \
  -F "whisper_model=base"
```

**参数说明**：
- `file`: 视频文件
- `strategy`: 去重策略 (douyin_stealth/standard/aggressive/extreme)
- `enable_transcription`: 是否转录
- `whisper_model`: Whisper模型

**响应**：

```json
{
  "code": 200,
  "task_id": "abc-123-def-456",
  "msg": "Processing and transcription task started"
}
```

### 查询综合处理状态

```bash
curl "http://localhost:8000/status/abc-123-def-456"
```

**响应（完成）**：

```json
{
  "status": "done",
  "processing": {
    "url": "/static/abc-123-def-456_out.mp4",
    "processing_info": {
      "strategy": "douyin_standard",
      "processing_time": 15.67
    }
  },
  "transcription": {
    "text": "转录的完整文本...",
    "summary": {
      "brief": "视频摘要...",
      "key_points": ["关键点1", "关键点2"]
    },
    "files": {
      "txt": "/static/abc-123_transcription/abc-123_transcript.txt",
      "srt": "/static/abc-123_transcription/abc-123_subtitle.srt"
    }
  }
}
```

---

## 批量处理

### Python脚本批量转录

```python
import requests
import time
import os

def batch_transcribe(video_dir):
    """批量转录视频目录"""
    
    results = []
    
    for filename in os.listdir(video_dir):
        if not filename.endswith(('.mp4', '.mov', '.avi')):
            continue
        
        video_path = os.path.join(video_dir, filename)
        
        # 上传并转录
        with open(video_path, 'rb') as f:
            response = requests.post(
                "http://localhost:8000/transcribe",
                files={"file": f},
                data={
                    "whisper_model": "base",
                    "language": "zh",
                    "enable_summary": "true"
                }
            )
        
        task_id = response.json()["task_id"]
        print(f"提交: {filename} -> {task_id}")
        
        results.append({
            "filename": filename,
            "task_id": task_id
        })
    
    # 等待并获取结果
    for item in results:
        print(f"\n等待 {item['filename']}...")
        
        while True:
            status_response = requests.get(
                f"http://localhost:8000/transcription_status/{item['task_id']}"
            )
            status = status_response.json()
            
            if status['status'] == 'done':
                result = status['result']
                print(f"✅ 完成: {result['transcription']['word_count']}字")
                print(f"   摘要: {result['summary']['brief']}")
                break
            elif status['status'] == 'error':
                print(f"❌ 失败: {status.get('msg')}")
                break
            
            time.sleep(5)

# 使用示例
batch_transcribe("./videos")
```

---

## 完整工作流

### 场景：视频搬运 + 内容分析

```bash
#!/bin/bash

VIDEO_FILE="source_video.mp4"

echo "步骤1: 上传视频，进行去重和转录"
RESPONSE=$(curl -s -X POST "http://localhost:8000/process_with_transcription" \
  -F "file=@${VIDEO_FILE}" \
  -F "strategy=douyin_aggressive" \
  -F "enable_transcription=true" \
  -F "whisper_model=medium")

TASK_ID=$(echo $RESPONSE | jq -r '.task_id')
echo "任务ID: $TASK_ID"

echo -e "\n步骤2: 等待处理完成"
while true; do
    STATUS=$(curl -s "http://localhost:8000/status/${TASK_ID}")
    STATE=$(echo $STATUS | jq -r '.status')
    
    echo "状态: $STATE"
    
    if [ "$STATE" = "done" ]; then
        echo "✅ 处理完成"
        break
    elif [ "$STATE" = "error" ]; then
        echo "❌ 处理失败"
        echo $STATUS | jq '.msg'
        exit 1
    fi
    
    sleep 5
done

echo -e "\n步骤3: 获取结果"
RESULT=$(curl -s "http://localhost:8000/status/${TASK_ID}")

# 提取信息
VIDEO_URL=$(echo $RESULT | jq -r '.processing.url')
TRANSCRIPT=$(echo $RESULT | jq -r '.transcription.text')
SUMMARY=$(echo $RESULT | jq -r '.transcription.summary.brief')

echo "视频URL: http://localhost:8000${VIDEO_URL}"
echo "摘要: $SUMMARY"
echo "转录文本: ${TRANSCRIPT:0:100}..."

echo -e "\n步骤4: 下载文件"
curl -o "processed_video.mp4" "http://localhost:8000${VIDEO_URL}"
curl -o "transcript.txt" "http://localhost:8000$(echo $RESULT | jq -r '.transcription.files.txt')"
curl -o "subtitle.srt" "http://localhost:8000$(echo $RESULT | jq -r '.transcription.files.srt')"

echo -e "\n✅ 所有文件已下载"
ls -lh processed_video.mp4 transcript.txt subtitle.srt
```

---

## JavaScript/Node.js示例

### 使用axios上传和查询

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

async function transcribeVideo(videoPath) {
    const form = new FormData();
    form.append('file', fs.createReadStream(videoPath));
    form.append('whisper_model', 'base');
    form.append('language', 'zh');
    form.append('enable_summary', 'true');
    
    // 1. 上传视频
    const uploadResponse = await axios.post(
        'http://localhost:8000/transcribe',
        form,
        {
            headers: form.getHeaders()
        }
    );
    
    const taskId = uploadResponse.data.task_id;
    console.log(`任务ID: ${taskId}`);
    
    // 2. 轮询状态
    while (true) {
        const statusResponse = await axios.get(
            `http://localhost:8000/transcription_status/${taskId}`
        );
        
        const status = statusResponse.data.status;
        console.log(`状态: ${status}`);
        
        if (status === 'done') {
            const result = statusResponse.data.result;
            
            console.log('\n✅ 转录完成');
            console.log(`字数: ${result.transcription.word_count}`);
            console.log(`摘要: ${result.summary.brief}`);
            console.log(`文件: ${JSON.stringify(result.files, null, 2)}`);
            
            return result;
        } else if (status === 'error') {
            throw new Error(`转录失败: ${statusResponse.data.msg}`);
        }
        
        await new Promise(resolve => setTimeout(resolve, 5000));
    }
}

// 使用
transcribeVideo('./video.mp4')
    .then(result => console.log('成功'))
    .catch(error => console.error('失败:', error));
```

---

## Python requests完整示例

```python
import requests
import time
from pathlib import Path

class VideoTranscriptionClient:
    """视频转录API客户端"""
    
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def transcribe(self, video_path, whisper_model="base", language="zh"):
        """转录视频"""
        
        with open(video_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/transcribe",
                files={"file": f},
                data={
                    "whisper_model": whisper_model,
                    "language": language,
                    "enable_summary": "true"
                }
            )
        
        response.raise_for_status()
        task_id = response.json()["task_id"]
        
        return self.wait_for_result(task_id)
    
    def process_and_transcribe(self, video_path, strategy="douyin_standard"):
        """视频去重 + 转录"""
        
        with open(video_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/process_with_transcription",
                files={"file": f},
                data={
                    "strategy": strategy,
                    "enable_transcription": "true",
                    "whisper_model": "base"
                }
            )
        
        response.raise_for_status()
        task_id = response.json()["task_id"]
        
        return self.wait_for_result(task_id)
    
    def wait_for_result(self, task_id, poll_interval=5):
        """等待任务完成"""
        
        print(f"等待任务 {task_id}...")
        
        while True:
            response = requests.get(
                f"{self.base_url}/transcription_status/{task_id}"
            )
            response.raise_for_status()
            status_data = response.json()
            
            status = status_data["status"]
            print(f"  状态: {status}")
            
            if status == "done":
                return status_data["result"]
            elif status == "error":
                raise Exception(f"任务失败: {status_data.get('msg')}")
            
            time.sleep(poll_interval)
    
    def download_file(self, url, output_path):
        """下载文件"""
        
        response = requests.get(f"{self.base_url}{url}", stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ 已下载: {output_path}")


# 使用示例
if __name__ == "__main__":
    client = VideoTranscriptionClient()
    
    # 转录视频
    result = client.transcribe("video.mp4", whisper_model="medium")
    
    print(f"\n转录结果:")
    print(f"字数: {result['transcription']['word_count']}")
    print(f"摘要: {result['summary']['brief']}")
    
    # 下载文件
    for fmt, url in result['files'].items():
        output_file = f"output.{fmt}"
        client.download_file(url, output_file)
```

---

## 测试API可用性

```bash
# 测试服务是否运行
curl http://localhost:8000/strategies

# 预期响应：策略列表
```

---

**完整API文档**: http://localhost:8000/docs
