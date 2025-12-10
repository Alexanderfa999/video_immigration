# Flutter App 快速启动指南

## 🚀 5分钟快速启动

### 1. 安装依赖
```bash
cd flutter_app
flutter pub get
```

### 2. 配置服务器
编辑 `lib/main.dart` 第16行:
```dart
VideoProvider(baseUrl: 'http://YOUR_SERVER_IP:8000')
```

### 3. 运行应用
```bash
# 连接Android设备
flutter devices

# 运行
flutter run
```

### 4. 构建APK
```bash
flutter build apk --release
# 输出: build/app/outputs/flutter-apk/app-release.apk
```

## 📱 使用步骤

1. 打开应用
2. 切换上传模式（单文件/批量）
3. 选择处理策略
4. 点击"添加视频"
5. 选择MP4/MOV文件
6. 点击"上传"按钮
7. 等待完成

## ⚙️ 功能说明

- **单文件模式**: 每次上传一个文件
- **批量模式**: 可选择多个文件
- **处理策略**: 
  - douyin_stealth (隐身)
  - douyin_standard (标准，推荐)
  - douyin_aggressive (激进)
  - douyin_extreme (极限)
- **音频转录**: 启用后自动生成字幕

## 🐛 故障排除

**无法连接服务器**
- 确保服务器运行中
- 使用服务器实际IP地址
- 检查网络连接

**文件选择失败**
- 授予存储权限
- 重启应用

**上传失败**
- 查看错误信息
- 点击重试按钮
- 检查文件格式

---
更多详情见: README_APP.md 和 FLUTTER_APP_SUMMARY.md
