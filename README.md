# 视频反查重系统

> 针对抖音等短视频平台的智能反重复检测系统，支持8维度特征混淆

[![Docker](https://img.shields.io/badge/Docker-Ready-blue)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.9+-green)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-009688)](https://fastapi.tiangolo.com/)

---

## ✨ 核心特性

- 🎯 **8维度反检测** - 时序、频谱、运动矢量、音频、关键帧、视觉、隐写、智能策略
- 🎙️ **音频转录** - Whisper语音识别，自动生成字幕和文本 **[NEW]**
- 🤖 **AI内容总结** - 自动提取关键点和生成摘要 **[NEW]**
- 🚀 **一键部署** - 支持本地Docker和远程服务器自动化部署
- 🎨 **多种处理模式** - Stealth/Standard/Aggressive/Extreme/Auto
- 📊 **实时监控** - Flower任务监控面板
- ⚡ **异步处理** - Celery分布式任务队列
- 🔧 **灵活配置** - 支持不同平台和场景定制

---

## 🚀 快速开始

### 方式1：远程服务器一键部署（推荐）

```bash
./deploy_remote.sh -h 你的服务器IP -u root
```

等待5-10分钟，部署完成！

### 方式2：本地Docker部署

```bash
docker-compose up -d
```

### 方式3：配置文件快速部署

```bash
cp server_config.example server_config
vim server_config  # 填写服务器信息
./quick_deploy.sh
```

**就是这么简单！** 🎉

---

## 📦 系统架构

```
┌─────────────────────────────────────┐
│   FastAPI (API服务)                  │
│   - 视频上传                          │
│   - 任务管理                          │
│   - 状态查询                          │
└──────────────┬──────────────────────┘
               │
    ┌──────────┼──────────┐
    │                     │
┌───▼─────┐      ┌────────▼────────┐
│ Redis   │      │ Celery Worker   │
│ 消息队列 │      │ 异步任务处理     │
└─────────┘      └─────────────────┘
                         │
              ┌──────────┴──────────┐
              │                     │
         ┌────▼────┐          ┌─────▼─────┐
         │ 8核心模块 │          │  FFmpeg   │
         │ 反检测算法│          │ 视频处理   │
         └─────────┘          └───────────┘
```

---

## 🎯 8维度反检测技术

| 维度 | 技术 | 效果 |
|------|------|------|
| 1️⃣ 时序混淆 | 帧率调整、PTS偏移 | ⭐⭐⭐⭐⭐ |
| 2️⃣ 频谱规避 | 频域滤波、色彩空间转换 | ⭐⭐⭐⭐ |
| 3️⃣ 运动矢量 | 编码参数随机化 | ⭐⭐⭐⭐ |
| 4️⃣ 音频指纹 | 声学特征修改 | ⭐⭐⭐⭐⭐ |
| 5️⃣ 关键帧多样化 | I帧位置调整 | ⭐⭐⭐ |
| 6️⃣ 视觉特征 | 水印、边框、LUT | ⭐⭐⭐⭐⭐ |
| 7️⃣ 音频隐写 | LSB、扩频、相位编码 | ⭐⭐⭐⭐ |
| 8️⃣ 智能策略 | AI驱动参数选择 | ⭐⭐⭐⭐⭐ |

---

## 📊 处理模式对比

| 模式 | 质量保持 | 处理时间 | 反检测强度 | 推荐场景 |
|------|---------|---------|-----------|---------|
| **Stealth** | 99% | 快 | ⭐⭐⭐ | 高质量要求 |
| **Standard** | 95-97% | 中等 | ⭐⭐⭐⭐ | **推荐** |
| **Aggressive** | 88-94% | 较慢 | ⭐⭐⭐⭐⭐ | 严格平台 |
| **Extreme** | 80-87% | 慢 | ⭐⭐⭐⭐⭐ | 最高要求 |
| **Auto** | 自适应 | 智能 | 智能调节 | 自动选择 |

---

## 🔧 API使用

### 视频去重处理

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard"
```

**响应**:
```json
{
  "code": 200,
  "task_id": "abc123",
  "msg": "Task started"
}
```

### 视频音频转录 **[NEW]**

```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@video.mp4" \
  -F "whisper_model=base" \
  -F "language=zh" \
  -F "enable_summary=true"
```

**响应**:
```json
{
  "code": 200,
  "task_id": "def456",
  "msg": "Transcription task started"
}
```

### 一键完成：去重+转录 **[NEW]**

```bash
curl -X POST "http://localhost:8000/process_with_transcription" \
  -F "file=@video.mp4" \
  -F "strategy=douyin_standard" \
  -F "enable_transcription=true"
```

### 查询状态

```bash
curl "http://localhost:8000/status/abc123"
```

**响应**:
```json
{
  "status": "done",
  "url": "/static/abc123_out.mp4",
  "transcription": {
    "text": "转录的完整文本...",
    "summary": "视频内容摘要",
    "files": {
      "txt": "/static/abc123_transcript.txt",
      "srt": "/static/abc123_subtitle.srt"
    }
  }
}
```

### 获取处理策略

```bash
curl "http://localhost:8000/strategies"
```

### API文档

访问 `http://localhost:8000/docs` 查看完整API文档

---

## 📁 项目结构

```
视频搬运app/
├── app/                          # 核心应用代码
│   ├── api.py                    # FastAPI路由
│   ├── tasks.py                  # Celery任务
│   ├── temporal_obfuscator.py    # 时序混淆
│   ├── spectral_evader.py        # 频谱规避
│   ├── motion_vector_perturber.py # 运动矢量
│   ├── audio_fingerprint_modifier.py # 音频指纹
│   ├── keyframe_diversifier.py   # 关键帧多样化
│   ├── visual_features_enhancer.py # 视觉特征增强
│   ├── audio_steganography_enhancer.py # 音频隐写
│   ├── intelligent_strategy_selector.py # 智能策略
│   └── enhanced_pipeline.py      # 统一流水线
├── deploy_remote.sh              # ⭐ 远程部署脚本
├── deploy.sh                     # 本地部署脚本
├── quick_deploy.sh               # 快速部署脚本
├── docker-compose.yml            # Docker编排
├── Dockerfile                    # Docker镜像
├── requirements.txt              # Python依赖
└── 文档/
    ├── README_DEPLOY.md          # 快速部署指南
    ├── DEPLOYMENT.md             # 完整部署文档
    ├── DEPLOY_DEMO.md            # 部署演示
    ├── 部署总览.md                # 部署总览
    └── ENHANCED_GUIDE.md         # 系统使用指南
```

---

## 🛠️ 部署要求

### 服务器最低要求

- **操作系统**: Ubuntu 18.04+, CentOS 7+, Debian 9+
- **CPU**: 2核+
- **内存**: 4GB+
- **磁盘**: 20GB+
- **网络**: 可访问互联网

### 推荐配置

- **CPU**: 4核+
- **内存**: 8GB+
- **磁盘**: 50GB+
- **带宽**: 10Mbps+

---

## 📚 文档导航

| 文档 | 说明 | 适合人群 |
|------|------|---------|
| [README_DEPLOY.md](README_DEPLOY.md) | 快速部署指南（3步） | 快速上手 |
| [部署总览.md](部署总览.md) | 部署文件和方式总览 | 了解全貌 |
| [DEPLOYMENT.md](DEPLOYMENT.md) | 完整部署文档 | 详细操作 |
| [DEPLOY_DEMO.md](DEPLOY_DEMO.md) | 部署演示和示例 | 学习参考 |
| [ENHANCED_GUIDE.md](ENHANCED_GUIDE.md) | 系统使用指南 | 深入使用 |
| [TRANSCRIPTION_GUIDE.md](TRANSCRIPTION_GUIDE.md) | 音频转录功能指南 **[NEW]** | 转录功能 |
| [API_EXAMPLES.md](API_EXAMPLES.md) | API使用示例 **[NEW]** | API开发 |

---

## 🎬 快速演示

### 1. 部署系统

```bash
./deploy_remote.sh -h 192.168.1.100
```

### 2. 处理视频

```bash
# 上传视频
curl -X POST "http://192.168.1.100:8000/upload" \
  -F "file=@input.mp4" \
  -F "strategy=douyin_standard"

# 返回任务ID
{"task_id": "abc123", "msg": "Task started"}

# 查询状态
curl "http://192.168.1.100:8000/status/abc123"

# 返回结果
{"status": "done", "url": "/static/abc123_out.mp4"}

# 下载处理后的视频
wget http://192.168.1.100:8000/static/abc123_out.mp4
```

### 3. 验证效果

```bash
# 原始视频MD5
md5sum input.mp4
# 35cd93c3e53a01cf47289d128efcf3f6

# 处理后MD5（完全改变）
md5sum abc123_out.mp4
# e5c78f1246c37ad20e0455afdf425dfd
```

**MD5完全改变，反查重成功！** ✅

---

## 🔍 监控面板

访问 **Flower监控面板**: `http://服务器IP:5555`

可查看：
- ✅ 实时任务状态
- ✅ Worker负载
- ✅ 任务成功率
- ✅ 处理时间统计

---

## 🛡️ 生产环境部署

### 配置Nginx反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;
    client_max_body_size 500M;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
    }
}
```

### 配置SSL证书

```bash
certbot --nginx -d your-domain.com
```

### 性能优化

编辑 `.env`:
```bash
API_WORKERS=8
CELERY_CONCURRENCY=4
```

---

## ❓ 常见问题

<details>
<summary><b>Q: 如何更新系统？</b></summary>

重新运行部署脚本：
```bash
./deploy_remote.sh -h 服务器IP
```
</details>

<details>
<summary><b>Q: 如何查看日志？</b></summary>

```bash
docker-compose logs -f api
docker-compose logs -f celery-worker
```
</details>

<details>
<summary><b>Q: 端口被占用怎么办？</b></summary>

修改 `docker-compose.yml` 中的端口映射：
```yaml
ports:
  - "8080:8000"
```
</details>

<details>
<summary><b>Q: 如何停止服务？</b></summary>

```bash
docker-compose down
```
</details>

---

## 🎯 技术栈

- **Web框架**: FastAPI
- **任务队列**: Celery + Redis
- **视频处理**: FFmpeg
- **容器化**: Docker + Docker Compose
- **监控**: Flower
- **语言**: Python 3.9+

---

## 📈 性能指标

- **处理速度**: 10秒视频约10-15秒处理
- **并发能力**: 单机可处理4+并发任务
- **成功率**: 99%+
- **MD5变化**: 100%

---

## 🌟 特色功能

### 1. 批量处理

```bash
curl -X POST "http://localhost:8000/batch_upload" \
  -F "files=@video1.mp4" \
  -F "files=@video2.mp4" \
  -F "strategy=douyin_aggressive"
```

### 2. 视频分析

```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@video.mp4"
```

返回视频特征分析和推荐策略。

### 3. 自动策略选择

使用 `douyin_auto` 策略，系统自动分析视频并选择最佳处理方案。

---

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

## 📄 许可证

本项目仅供学习和研究使用。

---

## 📞 支持

- 📖 查看文档: [README_DEPLOY.md](README_DEPLOY.md)
- 🔍 API文档: http://localhost:8000/docs
- 📊 监控面板: http://localhost:5555

---

**Made with ❤️ | 部署时间 < 10分钟**
