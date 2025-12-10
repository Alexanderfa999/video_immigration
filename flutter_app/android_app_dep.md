# Android App 部署文档

## 📋 目录

1. [环境要求](#环境要求)
2. [项目结构](#项目结构)
3. [依赖安装](#依赖安装)
4. [构建命令](#构建命令)
5. [安装部署](#安装部署)
6. [故障排除](#故障排除)
7. [配置说明](#配置说明)
8. [监控和测试](#监控和测试)

---

## 环境要求

### 必需软件

| 软件 | 版本要求 | 安装命令 |
|------|---------|---------|
| Flutter | 3.9+ | [官网安装](https://flutter.dev/docs/get-started/install) |
| Dart | 3.9+ | 随Flutter安装 |
| Android SDK | API 21+ | Android Studio |
| Java JDK | 11+ | `brew install openjdk@11` |

### 检查环境

```bash
# 检查Flutter环境
flutter doctor -v

# 检查Flutter版本
flutter --version

# 检查连接的设备
flutter devices

# 检查可用模拟器
flutter emulators
```

---

## 项目结构

```
flutter_app/
├── lib/                           # Dart源代码
│   ├── main.dart                  # 应用入口
│   ├── models/                    # 数据模型
│   │   └── video_file.dart
│   ├── services/                  # 服务层
│   │   └── upload_service.dart
│   ├── providers/                 # 状态管理
│   │   └── video_provider.dart
│   ├── screens/                   # 页面
│   │   └── upload_screen.dart
│   └── widgets/                   # 组件
│       └── video_list_item.dart
├── android/                       # Android原生配置
│   ├── app/
│   │   ├── build.gradle          # 应用级Gradle配置
│   │   └── src/main/
│   │       ├── AndroidManifest.xml
│   │       └── kotlin/
│   └── build.gradle              # 项目级Gradle配置
├── build/                        # 构建输出
│   └── app/outputs/flutter-apk/
│       └── app-release.apk       # 最终APK
├── pubspec.yaml                  # 依赖配置
└── README_APP.md                 # 应用文档
```

---

## 依赖安装

### 1. 安装Flutter依赖

```bash
# 进入项目目录
cd "/Users/qq/Documents/视频搬运app/flutter_app"

# 安装依赖包
flutter pub get
```

### 2. 依赖包清单

**核心依赖** (pubspec.yaml):
```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # 文件选择
  file_picker: ^8.1.4
  
  # HTTP客户端
  http: ^1.2.2
  dio: ^5.7.0
  
  # UUID生成
  uuid: ^4.5.1
  
  # 工具库
  path: ^1.9.1
  
  # 状态管理
  provider: ^6.1.2
```

### 3. 清理和重装

```bash
# 清理缓存
flutter clean

# 删除依赖锁文件
rm pubspec.lock

# 重新安装
flutter pub get
```

---

## 构建命令

### 基础构建

#### 1. Debug版本（开发测试）

```bash
# 构建Debug APK
flutter build apk --debug

# 输出位置
# build/app/outputs/flutter-apk/app-debug.apk
```

**特点**:
- 包含调试符号
- 体积较大 (~60MB)
- 支持热重载
- 可以查看详细日志

#### 2. Release版本（生产部署）

```bash
# 构建Release APK
flutter build apk --release

# 输出位置
# build/app/outputs/flutter-apk/app-release.apk
```

**特点**:
- 代码优化
- 体积较小 (~46MB)
- 性能最佳
- **推荐用于发布**

#### 3. 详细日志构建

```bash
# 显示详细构建过程
flutter build apk --release --verbose

# 保存日志到文件
flutter build apk --release --verbose 2>&1 | tee build_log.txt
```

### 高级构建选项

#### 1. 分架构构建（减小体积）

```bash
# 为不同CPU架构生成独立APK
flutter build apk --split-per-abi --release

# 生成3个APK:
# - app-armeabi-v7a-release.apk  (32位ARM)
# - app-arm64-v8a-release.apk    (64位ARM)
# - app-x86_64-release.apk       (64位x86)
```

**优点**:
- 每个APK体积减少约50%
- 用户只需下载对应架构的版本

#### 2. App Bundle（Google Play）

```bash
# 构建App Bundle
flutter build appbundle --release

# 输出位置
# build/app/outputs/bundle/release/app-release.aab
```

**优点**:
- Google Play推荐格式
- 自动优化下载大小
- 支持动态模块

#### 3. 指定构建号

```bash
# 自定义版本号和构建号
flutter build apk --release --build-name=1.0.0 --build-number=1
```

### 完整构建流程

```bash
# 推荐的完整构建流程
cd "/Users/qq/Documents/视频搬运app/flutter_app"

# 1. 清理之前的构建
flutter clean

# 2. 获取依赖
flutter pub get

# 3. 代码分析（可选）
flutter analyze

# 4. 构建Release APK
flutter build apk --release --verbose

# 5. 验证APK
ls -lh build/app/outputs/flutter-apk/app-release.apk
```

---

## 安装部署

### 方法1: ADB安装（推荐）

#### 安装到真机

```bash
# 1. 连接手机（USB调试模式）
adb devices

# 2. 安装APK
adb install build/app/outputs/flutter-apk/app-release.apk

# 3. 如果已安装，需要覆盖
adb install -r build/app/outputs/flutter-apk/app-release.apk
```

#### 安装到模拟器

```bash
# 1. 启动模拟器
flutter emulators --launch Pixel_7_GooglePlay

# 2. 等待模拟器启动
adb wait-for-device

# 3. 安装APK
adb install build/app/outputs/flutter-apk/app-release.apk
```

### 方法2: Flutter命令安装

```bash
# 连接设备后直接安装
flutter install

# 指定设备安装
flutter install -d <device-id>
```

### 方法3: 手动安装

```bash
# 1. 将APK复制到手机
adb push build/app/outputs/flutter-apk/app-release.apk /sdcard/Download/

# 2. 在手机上打开文件管理器
# 3. 导航到 Download 目录
# 4. 点击APK文件安装
```

### 方法4: 无线安装

```bash
# 1. 在同一WiFi网络下
# 2. 手机开启ADB无线调试
# 3. 连接设备
adb connect 192.168.1.100:5555

# 4. 安装APK
adb install build/app/outputs/flutter-apk/app-release.apk
```

---

## 故障排除

### 常见问题

#### 1. Gradle下载慢

**问题**: Gradle依赖下载缓慢或失败

**解决方案**:
```bash
# 方法1: 使用阿里云镜像
# 编辑 android/build.gradle
repositories {
    maven { url 'https://maven.aliyun.com/repository/google' }
    maven { url 'https://maven.aliyun.com/repository/jcenter' }
    maven { url 'https://maven.aliyun.com/repository/public' }
}

# 方法2: 使用本地Gradle
# 下载Gradle到本地，在gradle-wrapper.properties中指定
```

#### 2. 构建失败

**问题**: Build failed with an exception

**解决方案**:
```bash
# 1. 清理项目
flutter clean

# 2. 清理Gradle缓存
cd android
./gradlew clean

# 3. 删除.gradle目录
rm -rf ~/.gradle/caches

# 4. 重新构建
cd ..
flutter pub get
flutter build apk --release
```

#### 3. 内存不足

**问题**: OutOfMemoryError during build

**解决方案**:
```bash
# 编辑 android/gradle.properties
org.gradle.jvmargs=-Xmx4096m -XX:MaxPermSize=512m
org.gradle.daemon=true
org.gradle.parallel=true
```

#### 4. 签名错误

**问题**: Signing error or keystore not found

**解决方案**:
```bash
# Debug版本不需要签名
flutter build apk --debug

# Release版本使用默认签名
# Flutter会自动生成debug.keystore
```

#### 5. 依赖冲突

**问题**: Version conflict in dependencies

**解决方案**:
```bash
# 1. 查看依赖树
flutter pub deps

# 2. 更新依赖
flutter pub upgrade

# 3. 指定版本
# 在pubspec.yaml中指定具体版本号
```

### 调试命令

```bash
# 查看构建日志
flutter build apk --release --verbose

# 查看Gradle详细日志
cd android
./gradlew assembleRelease --info

# 查看设备日志
adb logcat | grep flutter

# 检查APK信息
aapt dump badging build/app/outputs/flutter-apk/app-release.apk
```

---

## 配置说明

### 应用配置

#### 1. 应用名称

**文件**: `android/app/src/main/AndroidManifest.xml`
```xml
<application
    android:label="视频反查重上传"
    ...>
```

#### 2. 应用图标

**位置**: `android/app/src/main/res/mipmap-*/`
- 替换ic_launcher.png文件
- 或使用flutter_launcher_icons包

#### 3. 版本号

**文件**: `pubspec.yaml`
```yaml
version: 1.0.0+1
# 格式: <版本名>+<构建号>
# 1.0.0 = versionName
# 1 = versionCode
```

#### 4. 最低SDK版本

**文件**: `android/app/build.gradle`
```gradle
android {
    defaultConfig {
        minSdkVersion 21    // Android 5.0
        targetSdkVersion 33 // Android 13
    }
}
```

### 网络权限

**文件**: `android/app/src/main/AndroidManifest.xml`
```xml
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"/>
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"/>
```

### 服务器地址配置

**文件**: `lib/main.dart`
```dart
VideoProvider(baseUrl: 'http://YOUR_SERVER_IP:8000')
```

**注意**:
- 真机测试: 使用局域网IP (如 `192.168.1.100`)
- 模拟器测试: 使用 `10.0.2.2` 访问本机
- 生产环境: 使用域名或公网IP

---

## 实用脚本

### 一键构建脚本

创建 `build.sh`:
```bash
#!/bin/bash
set -e

echo "🚀 开始构建Android应用..."

# 清理
echo "📦 清理之前的构建..."
flutter clean

# 获取依赖
echo "📥 安装依赖..."
flutter pub get

# 代码分析
echo "🔍 分析代码..."
flutter analyze

# 构建APK
echo "🔨 构建Release APK..."
flutter build apk --release --verbose

# 显示结果
echo "✅ 构建完成!"
ls -lh build/app/outputs/flutter-apk/app-release.apk

# 计算MD5
echo "🔐 APK MD5:"
md5 build/app/outputs/flutter-apk/app-release.apk
```

使用:
```bash
chmod +x build.sh
./build.sh
```

### 一键部署脚本

创建 `deploy.sh`:
```bash
#!/bin/bash
set -e

echo "📱 部署到设备..."

# 检查设备
if ! adb devices | grep -q "device$"; then
    echo "❌ 未检测到设备，请连接手机并启用USB调试"
    exit 1
fi

# 构建
./build.sh

# 安装
echo "📲 安装APK..."
adb install -r build/app/outputs/flutter-apk/app-release.apk

# 启动应用
echo "🚀 启动应用..."
adb shell am start -n com.example.flutter_app/.MainActivity

echo "✅ 部署完成!"
```

---

## 性能优化

### 减小APK体积

```bash
# 1. 使用分架构构建
flutter build apk --split-per-abi --release

# 2. 启用代码压缩
# android/app/build.gradle
buildTypes {
    release {
        minifyEnabled true
        shrinkResources true
    }
}

# 3. 移除未使用的资源
flutter build apk --release --tree-shake-icons
```

### 加快构建速度

```bash
# 1. 启用Gradle并行构建
# android/gradle.properties
org.gradle.parallel=true
org.gradle.daemon=true
org.gradle.caching=true

# 2. 增加内存
org.gradle.jvmargs=-Xmx4096m

# 3. 使用本地Maven缓存
```

---

## 发布清单

### Release前检查

- [ ] 更新版本号 (pubspec.yaml)
- [ ] 修改应用名称和图标
- [ ] 配置正确的服务器地址
- [ ] 移除调试代码和日志
- [ ] 运行代码分析 (`flutter analyze`)
- [ ] 测试所有功能
- [ ] 构建Release APK
- [ ] 在真机上测试
- [ ] 签名APK（生产环境）
- [ ] 准备应用商店资料

### 发布到Google Play

```bash
# 1. 构建App Bundle
flutter build appbundle --release

# 2. 生成签名密钥（首次）
keytool -genkey -v -keystore upload-keystore.jks \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -alias upload

# 3. 配置签名（android/key.properties）
storePassword=<password>
keyPassword=<password>
keyAlias=upload
storeFile=<path-to-keystore>

# 4. 上传到Google Play Console
```

---

## 监控和测试

### 模拟器日志监控

#### 1. 实时查看应用日志

```bash
# 基础日志监控（只看Flutter相关）
adb logcat | grep flutter

# 查看完整应用日志
adb logcat | grep com.example.flutter_app

# 查看错误日志
adb logcat *:E | grep flutter

# 同时查看Flutter和Dart日志
adb logcat | grep -E "flutter|DartVM"
```

#### 2. 高级日志过滤

```bash
# 查看特定组件日志
adb logcat | grep "VideoProvider\|UploadService"

# 查看网络请求日志
adb logcat | grep -E "HTTP|DioError|Connection"

# 查看文件选择日志
adb logcat | grep "FilePicker"

# 保存日志到文件
adb logcat | grep flutter > app_logs.txt

# 带时间戳的日志
adb logcat -v time | grep flutter
```

#### 3. 性能监控

```bash
# 查看内存使用
adb shell dumpsys meminfo com.example.flutter_app

# 查看CPU使用
adb shell top -n 1 | grep com.example.flutter_app

# 查看FPS（帧率）
adb shell dumpsys gfxinfo com.example.flutter_app

# 查看网络流量
adb shell dumpsys package com.example.flutter_app | grep "Network"
```

### 应用状态监控

#### 1. 查看应用信息

```bash
# 检查应用是否安装
adb shell pm list packages | grep flutter_app

# 查看应用详细信息
adb shell dumpsys package com.example.flutter_app

# 查看应用版本
adb shell dumpsys package com.example.flutter_app | grep versionName

# 查看应用权限
adb shell dumpsys package com.example.flutter_app | grep permission
```

#### 2. 应用生命周期监控

```bash
# 查看当前运行的Activity
adb shell dumpsys activity | grep com.example.flutter_app

# 查看应用是否在前台
adb shell dumpsys activity activities | grep com.example.flutter_app

# 查看应用进程
adb shell ps | grep flutter_app
```

### 功能测试脚本

#### 1. 完整测试脚本 (monitor_app.sh)

创建 `monitor_app.sh`:
```bash
#!/bin/bash

APP_PACKAGE="com.example.flutter_app"
LOG_FILE="app_test_$(date +%Y%m%d_%H%M%S).log"

echo "📱 开始监控 Flutter App"
echo "📝 日志文件: $LOG_FILE"
echo "----------------------------------------"

# 1. 检查应用是否安装
echo "✅ 检查应用安装状态..."
if adb shell pm list packages | grep -q "$APP_PACKAGE"; then
    echo "   应用已安装"
    VERSION=$(adb shell dumpsys package $APP_PACKAGE | grep versionName | head -1)
    echo "   $VERSION"
else
    echo "   ❌ 应用未安装"
    exit 1
fi

# 2. 启动应用
echo ""
echo "🚀 启动应用..."
adb shell am start -n $APP_PACKAGE/.MainActivity
sleep 3

# 3. 检查应用是否运行
echo ""
echo "🔍 检查应用状态..."
if adb shell ps | grep -q "$APP_PACKAGE"; then
    PID=$(adb shell ps | grep "$APP_PACKAGE" | awk '{print $2}')
    echo "   ✅ 应用正在运行 (PID: $PID)"
else
    echo "   ❌ 应用未运行"
    exit 1
fi

# 4. 监控内存
echo ""
echo "💾 内存使用情况:"
adb shell dumpsys meminfo $APP_PACKAGE | grep -A 5 "App Summary"

# 5. 实时日志
echo ""
echo "📋 实时日志 (按Ctrl+C停止):"
echo "----------------------------------------"
adb logcat -c  # 清除旧日志
adb logcat | grep -E "flutter|$APP_PACKAGE" | tee -a "$LOG_FILE"
```

使用:
```bash
chmod +x monitor_app.sh
./monitor_app.sh
```

#### 2. 自动化测试脚本 (test_app.sh)

创建 `test_app.sh`:
```bash
#!/bin/bash

APP_PACKAGE="com.example.flutter_app"
TEST_VIDEO="/sdcard/Movies/5分钟可以学这么多东西？！ #美剧 #英语口语 #英语没那么难 #英语听力 #看美剧学英语.mp4"

echo "🧪 开始自动化测试"
echo "----------------------------------------"

# 清除日志
adb logcat -c

# 1. 启动应用
echo "1️⃣ 启动应用..."
adb shell am start -n $APP_PACKAGE/.MainActivity
sleep 3

# 2. 检查启动日志
echo "2️⃣ 检查启动日志..."
LAUNCH_TIME=$(adb logcat -d | grep "Displayed $APP_PACKAGE" | tail -1)
if [ -n "$LAUNCH_TIME" ]; then
    echo "   ✅ $LAUNCH_TIME"
else
    echo "   ⚠️ 未找到启动时间记录"
fi

# 3. 检查渲染引擎
echo "3️⃣ 检查渲染引擎..."
IMPELLER=$(adb logcat -d | grep "Impeller" | head -1)
if [ -n "$IMPELLER" ]; then
    echo "   ✅ $IMPELLER"
fi

# 4. 检查错误
echo "4️⃣ 检查错误日志..."
ERRORS=$(adb logcat -d *:E | grep -E "flutter|$APP_PACKAGE" | tail -5)
if [ -n "$ERRORS" ]; then
    echo "   ⚠️ 发现错误:"
    echo "$ERRORS"
else
    echo "   ✅ 无错误"
fi

# 5. 检查测试文件
echo "5️⃣ 检查测试视频..."
if adb shell ls "$TEST_VIDEO" 2>/dev/null; then
    SIZE=$(adb shell ls -lh "$TEST_VIDEO" | awk '{print $4}')
    echo "   ✅ 测试视频存在 (大小: $SIZE)"
else
    echo "   ❌ 测试视频不存在"
fi

# 6. 监控5秒
echo "6️⃣ 监控应用运行 (5秒)..."
timeout 5 adb logcat | grep -E "flutter|VideoProvider|UploadService" &
sleep 6

echo ""
echo "✅ 测试完成"
```

使用:
```bash
chmod +x test_app.sh
./test_app.sh
```

### 网络调试

#### 1. 检查网络连接

```bash
# 测试模拟器到主机的连接
adb shell ping -c 4 10.0.2.2

# 测试到服务器的连接（假设服务器在主机8000端口）
adb shell curl -I http://10.0.2.2:8000/health

# 查看网络状态
adb shell dumpsys connectivity
```

#### 2. 抓包分析

```bash
# 方法1: 使用tcpdump（需要root）
adb shell tcpdump -i any -s 0 -w /sdcard/capture.pcap
adb pull /sdcard/capture.pcap

# 方法2: 查看HTTP日志
adb logcat | grep -E "HTTP|okhttp"
```

#### 3. 服务器连接测试

```bash
# 模拟器特殊IP说明
# 10.0.2.2 = 主机的localhost
# 127.0.0.1 = 模拟器自己的localhost

# 测试后端API可用性
adb shell curl http://10.0.2.2:8000/api/health

# 测试上传端点
adb shell curl -X POST http://10.0.2.2:8000/upload \
  -F "file=@/sdcard/test.mp4" \
  -F "strategy=douyin_standard"
```

### 崩溃调试

#### 1. 捕获崩溃日志

```bash
# 实时监控崩溃
adb logcat | grep -E "FATAL|AndroidRuntime|flutter"

# 查看最近的崩溃
adb logcat -d | grep -A 50 "FATAL"

# 保存崩溃报告
adb logcat -d > crash_report.txt
```

#### 2. ANR (应用无响应) 检测

```bash
# 检查ANR日志
adb shell ls /data/anr/

# 导出ANR traces
adb pull /data/anr/traces.txt
```

### 文件系统调试

#### 1. 查看应用文件

```bash
# 查看应用私有目录
adb shell ls -la /data/data/com.example.flutter_app/

# 查看缓存目录
adb shell ls -la /data/user/0/com.example.flutter_app/cache/

# 查看file_picker缓存
adb shell ls -la /data/user/0/com.example.flutter_app/cache/file_picker/

# 查看SharedPreferences
adb shell cat /data/data/com.example.flutter_app/shared_prefs/*.xml
```

#### 2. 上传测试文件

```bash
# 上传视频到模拟器
adb push test_video.mp4 /sdcard/Movies/

# 上传多个文件
adb push test_videos/* /sdcard/Movies/

# 查看已上传文件
adb shell ls -lh /sdcard/Movies/

# 刷新媒体库
adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE \
  -d file:///sdcard/Movies/test_video.mp4
```

### 性能分析

#### 1. Flutter DevTools（推荐）

```bash
# 在Debug模式下运行应用
flutter run

# 在浏览器中打开DevTools
flutter pub global activate devtools
flutter pub global run devtools
```

#### 2. 帧率监控

```bash
# 开启GPU渲染分析
adb shell setprop debug.hwui.profile visual_bars

# 关闭GPU渲染分析
adb shell setprop debug.hwui.profile false
```

### 常见问题检查清单

```bash
# 一键检查脚本
echo "🔍 Flutter App 健康检查"
echo "----------------------------------------"

echo "1. 设备连接:"
adb devices

echo ""
echo "2. 应用安装:"
adb shell pm list packages | grep flutter_app

echo ""
echo "3. 应用运行:"
adb shell ps | grep flutter_app

echo ""
echo "4. 最近错误:"
adb logcat -d *:E | grep flutter | tail -3

echo ""
echo "5. 内存使用:"
adb shell dumpsys meminfo com.example.flutter_app | grep "TOTAL:"

echo ""
echo "6. 网络连通:"
adb shell ping -c 2 10.0.2.2

echo "----------------------------------------"
```

### 测试最佳实践

1. **日志级别**
   - Debug构建: 详细日志
   - Release构建: 只记录错误

2. **监控重点**
   - 文件选择是否成功
   - UUID是否正确生成
   - 上传进度是否更新
   - 网络请求是否成功
   - 任务状态是否正确轮询

3. **性能指标**
   - 启动时间: < 3秒
   - 内存占用: < 200MB
   - 帧率: 稳定60fps
   - 上传速度: 根据网络情况

4. **问题诊断流程**
   ```
   问题出现
   ↓
   查看实时日志 (adb logcat)
   ↓
   检查网络连接 (ping 10.0.2.2)
   ↓
   验证后端状态 (curl API)
   ↓
   检查文件权限 (ls -la)
   ↓
   查看崩溃报告 (grep FATAL)
   ```

---

## 快速参考

### 常用命令速查

```bash
# 环境检查
flutter doctor -v

# 获取依赖
flutter pub get

# 清理项目
flutter clean

# 构建Debug
flutter build apk --debug

# 构建Release
flutter build apk --release

# 详细日志
flutter build apk --release --verbose

# 安装到设备
adb install app-release.apk

# 查看设备
adb devices

# 查看日志
adb logcat | grep flutter
```

### 目录位置

| 文件/目录 | 位置 |
|----------|------|
| 源代码 | `lib/` |
| 依赖配置 | `pubspec.yaml` |
| Android配置 | `android/` |
| 构建输出 | `build/app/outputs/` |
| Release APK | `build/app/outputs/flutter-apk/app-release.apk` |

---

## 更新日志

| 版本 | 日期 | 说明 |
|------|------|------|
| 1.0.0 | 2024-11-28 | 初始版本 |
| | | - 完成基础功能开发 |
| | | - 实现视频上传 |
| | | - 集成UUID生成 |

---

**文档版本**: v1.0  
**最后更新**: 2024-11-28  
**维护者**: Claude Code
