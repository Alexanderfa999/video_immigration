# dev.md - 视频指纹去重 App 开发文档

**版本:** v1.0.0  
**更新时间:** 2025-11
**描述:** 本文档详细描述了视频指纹编码修改（去重）App 的前后端架构、核心算法实现、代码结构及容器化部署方案。

---

## 1. 项目概述

本项目旨在开发一个能够通过修改视频底层数据和视听特征，从而改变视频“指纹”的应用程序。主要解决社交媒体平台上传视频时的重复判定问题。

### 核心功能
1.  **视频上传:** 支持大文件分片上传。
2.  **去重处理:** 后端异步调用 FFmpeg 进行深度处理。
3.  **多级策略:** 提供“极速（仅MD5）”、“智能（微调）”、“强力（深度重编码）”三种模式。
4.  **结果下载:** 处理完成后生成新视频供用户下载。

---

## 2. 系统架构设计

采用 **异步任务队列** 架构，确保视频处理不阻塞 Web 服务。

### 2.1 架构图解
```mermaid
graph LR
    User[用户端 App] -->|1.上传视频| API[API Gateway (FastAPI)]
    API -->|2.生成任务| Redis[Redis 消息队列]
    API -->|3.存临时文件| Storage[本地/OSS存储]
    Worker[Celery Worker] -->|4.获取任务| Redis
    Worker -->|5.调用引擎| FFmpeg[FFmpeg 视频处理]
    FFmpeg -->|6.生成新视频| Storage
    User -->|7.轮询状态/下载| API
```

### 2.2 技术栈选型
*   **前端:** Uni-app (Vue3) - 跨平台支持 iOS/Android/小程序。
*   **后端:** Python 3.9 + FastAPI - 高性能异步 Web 框架。
*   **任务队列:** Celery + Redis - 分布式异步任务处理。
*   **核心引擎:** FFmpeg - 视频编解码与滤镜处理。
*   **部署:** Docker + Docker Compose。

---

## 3. 核心去重策略 (FFmpeg 算法)

这是本项目的核心竞争力，通过不同的 FFmpeg 参数组合实现不同程度的去重。

| 策略名称 | 适用场景 | 处理手段 | 耗时 |
| :--- | :--- | :--- | :--- |
| **极速模式** | 防止MD5碰撞 | 修改文件元数据，不涉及编解码。 | 秒级 |
| **智能模式** | 一般平台查重 | 1%加速、移除Exif、微调亮度/对比度、CBR重编码。 | 中等 |
| **强力模式** | 严格审核平台 | 智能模式基础 + 随机微噪点 + 画面微裁剪(Crop) + 音频变调。 | 较慢 |

**核心 FFmpeg 滤镜链示例:**
```bash
# 强力模式参考命令
ffmpeg -i input.mp4 \
  -vf "setpts=1.01*PTS,crop=in_w-4:in_h-4:2:2,eq=brightness=0.01:contrast=1.01,noise=alls=1:allf=t+u" \
  -af "atempo=0.99" \
  -map_metadata -1 \
  -c:v libx264 -x264-params nal-hrd=cbr -b:v 2M \
  output.mp4
```

---

## 4. 后端开发方案 (Python)

### 4.1 目录结构
```text
video_dedup_backend/
├── app/
│   ├── __init__.py
│   ├── api.py           # FastAPI 接口
│   ├── tasks.py         # Celery 任务定义 (FFmpeg逻辑)
│   ├── config.py        # 配置 (Redis URL, 路径)
│   └── utils.py         # 工具函数
├── temp_uploads/        # 临时文件存储 (生产环境建议挂载 Volume)
├── Dockerfile           # 构建镜像
├── docker-compose.yml   # 编排文件
└── requirements.txt     # 依赖包
```

### 4.2 `requirements.txt`
```text
fastapi
uvicorn[standard]
python-multipart
celery
redis
requests
```

### 4.3 接口服务 (`app/api.py`)
```python
from fastapi import FastAPI, UploadFile, File, Form
from app.tasks import process_video_task
from celery.result import AsyncResult
import shutil
import os
import uuid

app = FastAPI()
UPLOAD_DIR = "/app/temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload")
async def upload_video(file: UploadFile = File(...), strategy: str = Form("smart")):
    # 1. 生成任务ID
    task_id = str(uuid.uuid4())
    file_ext = file.filename.split('.')[-1]
    # 2. 保存原始文件
    input_path = os.path.join(UPLOAD_DIR, f"{task_id}.{file_ext}")
    
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 3. 派发异步任务
    process_video_task.delay(task_id, input_path, strategy)
    
    return {"code": 200, "task_id": task_id, "msg": "Task started"}

@app.get("/status/{task_id}")
async def get_status(task_id: str):
    res = AsyncResult(task_id)
    if res.state == 'SUCCESS':
        return {"status": "done", "url": res.result['url']}
    elif res.state == 'FAILURE':
        return {"status": "error", "msg": str(res.info)}
    return {"status": "processing"}
```

### 4.4 任务处理 (`app/tasks.py`)
```python
from celery import Celery
import subprocess
import os

# Redis 连接配置
celery = Celery('video_tasks', broker='redis://redis:6379/0', backend='redis://redis:6379/1')

@celery.task(bind=True)
def process_video_task(self, task_id, input_path, strategy):
    output_filename = f"{task_id}_out.mp4"
    output_path = os.path.join(os.path.dirname(input_path), output_filename)
    
    # 构建滤镜参数
    vf_filters = []
    af_filters = []
    
    if strategy in ['smart', 'deep']:
        vf_filters.append("eq=brightness=0.01:saturation=1.01") # 微调色彩
        vf_filters.append("setpts=0.99*PTS") # 1% 视频加速
        af_filters.append("atempo=1.01")     # 1% 音频加速
        
    if strategy == 'deep':
        vf_filters.append("crop=in_w-2:in_h-2:1:1") # 裁剪边缘
        vf_filters.append("noise=alls=1:allf=t+u")  # 增加极微弱噪点

    # 组装 FFmpeg 命令
    cmd = ['ffmpeg', '-y', '-i', input_path]
    
    if vf_filters:
        cmd.extend(['-vf', ",".join(vf_filters)])
    if af_filters:
        cmd.extend(['-af', ",".join(af_filters)])
        
    # 编码参数与元数据清除
    cmd.extend([
        '-c:v', 'libx264', '-preset', 'veryfast',
        '-map_metadata', '-1', 
        output_path
    ])
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 清理原始文件
        if os.path.exists(input_path):
            os.remove(input_path)
            
        # 返回下载路径 (生产环境应返回 OSS URL)
        # 注意：这里返回的是相对路径或静态资源URL
        return {"url": f"/static/{output_filename}"}
        
    except subprocess.CalledProcessError as e:
        raise Exception("FFmpeg encoding failed")
```

---

## 5. 前端开发逻辑 (Uni-app)

### 5.1 交互流程
1.  **选择视频:** `uni.chooseVideo`
2.  **上传视频:** `uni.uploadFile` -> POST `/upload`
    *   *参数:* `file`, `strategy` (smart/deep)
    *   *响应:* 获得 `task_id`
3.  **轮询状态:** 使用 `setInterval` 每 2s 请求 GET `/status/{task_id}`
4.  **处理完成:**
    *   状态变为 `done`: 显示“保存到相册”按钮。
    *   调用 `uni.downloadFile` + `uni.saveVideoToPhotosAlbum`。

---

## 6. 部署运维方案 (Docker)

### 6.1 Dockerfile
用于构建包含 Python 和 FFmpeg 的统一镜像。

```dockerfile
FROM python:3.9-slim-buster

# 1. 安装系统依赖和 FFmpeg
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# 2. 设置环境
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. 复制代码
COPY . .

# 4. 创建上传目录
RUN mkdir -p /app/temp_uploads
```

### 6.2 docker-compose.yml
一键启动所有服务。

```yaml
version: '3.8'

services:
  # 消息中间件
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

  # API 服务
  api:
    build: .
    command: uvicorn app.api:app --host 0.0.0.0 --port 8000
    volumes:
      - ./temp_uploads:/app/temp_uploads # 挂载目录以共享文件
    ports:
      - "8000:8000"
    depends_on:
      - redis

  # 消费者 Worker (处理视频)
  worker:
    build: .
    command: celery -A app.tasks worker --loglevel=info --concurrency=2
    volumes:
      - ./temp_uploads:/app/temp_uploads # 必须挂载同一目录才能读取视频
    depends_on:
      - redis
```

### 6.3 启动命令
```bash
# 构建并后台启动
docker-compose up -d --build

# 查看日志
docker-compose logs -f
```

---

## 7. 生产环境注意事项

1.  **存储分离 (关键):**
    *   当前的方案将文件存在服务器本地 (`temp_uploads`)，如果在多台服务器部署 Worker，文件将无法共享。
    *   **生产建议:** 使用 **MinIO** (自建) 或 **阿里云 OSS / AWS S3**。Worker 处理完视频后上传至 OSS，返回 OSS 的签名 URL。

2.  **带宽成本:**
    *   视频上传下载极耗带宽。
    *   **建议:** 前端使用 OSS 直传 (Presigned URL)，避免流量经过 API 服务器。

3.  **安全性:**
    *   添加用户认证 (JWT Token)。
    *   限制上传文件大小 (如 500MB) 和格式 (MP4/MOV)。

4.  **任务超时:**
    *   FFmpeg 处理大视频可能需要几分钟，确保 Nginx/Gateway 的超时时间设置足够长，或者仅依赖轮询机制。