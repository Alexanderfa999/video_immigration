# 实时监控指南

## 📋 监控脚本说明

已创建3个监控脚本，用于实时监控上传和后端处理情况：

### 1. monitor_upload.sh - 前端应用监控
**位置**: `flutter_app/monitor_upload.sh`

**功能**:
- 监控Flutter应用日志
- 显示文件选择、上传进度、错误信息
- 彩色输出，易于识别

**使用方法**:
```bash
cd "/Users/qq/Documents/视频搬运app/flutter_app"
./monitor_upload.sh
```

---

### 2. monitor_backend.sh - 后端服务监控
**位置**: `monitor_backend.sh`

**功能**:
- 监控后端服务状态
- 显示HTTP请求
- 显示活动连接数

**使用方法**:
```bash
cd "/Users/qq/Documents/视频搬运app"
./monitor_backend.sh
```

---

### 3. monitor_all.sh - 完整系统监控 ⭐ 推荐
**位置**: `monitor_all.sh`

**功能**:
- 同时监控前端和后端
- 系统状态检查
- 网络连接测试
- 完整的日志输出

**使用方法**:
```bash
cd "/Users/qq/Documents/视频搬运app"
./monitor_all.sh
```

---

## 🚀 快速开始

### 方案A: 使用综合监控（推荐）

在**一个终端**中运行：

```bash
cd "/Users/qq/Documents/视频搬运app"
./monitor_all.sh
```

这会自动检查并监控所有组件。

---

### 方案B: 分别监控前后端

**终端1 - 监控前端**:
```bash
cd "/Users/qq/Documents/视频搬运app/flutter_app"
./monitor_upload.sh
```

**终端2 - 监控后端**:
```bash
cd "/Users/qq/Documents/视频搬运app"
./monitor_backend.sh
```

---

## 📊 监控内容说明

### 前端日志关键字

| 日志内容 | 说明 |
|---------|------|
| `[VideoProvider]` | 视频状态管理日志 |
| `[UploadService]` | 上传服务日志 |
| `FilePickerUtils` | 文件选择日志 |
| `DioError` | 网络错误 |
| `Exception` | 异常信息 |

### 后端日志关键字

| 日志内容 | 说明 |
|---------|------|
| `POST /upload` | 上传请求 |
| `POST /transcribe` | 转录请求 |
| `GET /status/{task_id}` | 状态查询 |
| `INFO` | 一般信息 |
| `ERROR` | 错误信息 |

---

## 🔍 详细监控命令

如果需要更细致的监控，可以使用以下命令：

### 1. 只监控应用打印日志
```bash
adb logcat | grep --line-buffered "flutter:"
```

### 2. 监控VideoProvider
```bash
adb logcat | grep --line-buffered "\[VideoProvider\]"
```

### 3. 监控UploadService
```bash
adb logcat | grep --line-buffered "\[UploadService\]"
```

### 4. 监控所有错误
```bash
adb logcat | grep --line-buffered -E "Error|Exception|Failed"
```

### 5. 监控文件选择
```bash
adb logcat | grep --line-buffered "FilePicker"
```

### 6. 监控网络请求
```bash
adb logcat | grep --line-buffered -E "HTTP|Dio"
```

### 7. 监控上传进度
```bash
adb logcat | grep --line-buffered "Progress:"
```

### 8. 后端服务日志（如果在后台运行）
查看后台进程输出需要检查shell ID，然后：
```bash
# 使用之前启动的后台任务ID
# 例如: 4a5c6d
```

---

## 🎯 实际测试流程

### 步骤1: 启动后端服务（如果未运行）
```bash
cd "/Users/qq/Documents/视频搬运app"
source venv/bin/activate
BASE_DIR="/Users/qq/Documents/视频搬运app" uvicorn app.api:app --host 0.0.0.0 --port 8000 --reload
```

### 步骤2: 启动监控
**新开一个终端**:
```bash
cd "/Users/qq/Documents/视频搬运app"
./monitor_all.sh
```

### 步骤3: 在模拟器中测试
1. 打开Flutter应用
2. 点击"选择视频"
3. 选择测试视频文件
4. 点击"上传"按钮

### 步骤4: 观察日志
监控窗口会实时显示：
- ✅ 文件选择成功
- ✅ 上传开始
- ✅ 上传进度
- ✅ 服务器响应
- ✅ 任务ID
- ✅ 处理状态

---

## 🐛 问题诊断

### 如果看不到日志
1. **检查应用是否运行**:
   ```bash
   adb shell ps | grep flutter_app
   ```

2. **检查logcat权限**:
   ```bash
   adb logcat -c  # 清除日志
   adb logcat -d | head -10  # 测试读取
   ```

3. **重启应用**:
   ```bash
   adb shell am force-stop com.example.flutter_app
   adb shell am start -n com.example.flutter_app/.MainActivity
   ```

### 如果后端没有收到请求

1. **测试网络连接**:
   ```bash
   adb shell ping -c 3 10.0.2.2
   ```

2. **检查服务器运行**:
   ```bash
   lsof -i :8000
   ```

3. **查看防火墙设置**:
   确保端口8000未被阻止

---

## 📝 日志示例

### 正常上传流程的日志

```
[VideoProvider] uploadVideo called for: abc123-uuid
[VideoProvider] Video path: /data/user/0/com.example.flutter_app/cache/file_picker/xxx.mp4
[VideoProvider] Video name: test_video.mp4
[VideoProvider] Enable transcription: false
[VideoProvider] Selected strategy: douyin_standard
[VideoProvider] Setting status to uploading
[VideoProvider] Uploading without transcription
[UploadService] Starting upload for: /data/user/.../xxx.mp4
[UploadService] Base URL: http://10.0.2.2:8000
[UploadService] Strategy: douyin_standard
[UploadService] File size: 45927870 bytes
[UploadService] File name: test_video.mp4
[UploadService] Sending POST to: http://10.0.2.2:8000/upload
[UploadService] Progress: 1048576/45927870
[UploadService] Progress: 2097152/45927870
...
[UploadService] Response status: 200
[UploadService] Response data: {task_id: task_abc123, status: pending}
[VideoProvider] Upload successful, task ID: task_abc123
```

### 错误日志示例

```
[UploadService] DioException: DioExceptionType.connectionTimeout
[UploadService] Error message: Connection timeout
[VideoProvider] Upload failed: Exception: Network error: Connection timeout
```

---

## 💡 高级技巧

### 1. 保存日志到文件
```bash
./monitor_all.sh 2>&1 | tee upload_test_$(date +%Y%m%d_%H%M%S).log
```

### 2. 只显示错误
```bash
adb logcat | grep --line-buffered -E "Error|Exception|Failed|failed"
```

### 3. 时间戳日志
```bash
adb logcat -v time | grep --line-buffered "flutter:"
```

### 4. 监控特定PID
```bash
# 先获取应用PID
APP_PID=$(adb shell ps | grep flutter_app | awk '{print $2}')
adb logcat --pid=$APP_PID
```

---

## 🔧 故障排除

### 问题1: 脚本无法执行
```bash
chmod +x /Users/qq/Documents/视频搬运app/*.sh
chmod +x /Users/qq/Documents/视频搬运app/flutter_app/*.sh
```

### 问题2: grep命令不支持颜色
移除脚本中的颜色代码，或者使用基础grep

### 问题3: 日志刷新太快
添加 `| less` 或保存到文件：
```bash
./monitor_all.sh | tee monitor.log
```

---

## ⚙️ 后端实时日志

由于后端在后台运行，查看实时日志的方法：

### 方法1: 查看uvicorn输出（如果在前台运行）
直接在启动后端的终端看输出

### 方法2: 使用Python logging
后端已有日志输出，启动时会显示所有请求

### 方法3: 监控文件上传
```bash
# 监控temp_uploads目录
watch -n 1 'ls -lh temp_uploads/ | tail -10'
```

### 方法4: 监控网络连接
```bash
# 实时查看连接
watch -n 1 'lsof -i :8000'
```

---

## 📚 相关文档

- 部署文档: `flutter_app/android_app_dep.md`
- 应用文档: `FLUTTER_APP_SUMMARY.md`
- 测试报告: `EMULATOR_TEST.md`

---

**最后更新**: 2024-11-30
**创建者**: Claude Code
