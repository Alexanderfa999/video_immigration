# 视频反查重上传 - Flutter Android App

视频反查重系统的Android前端应用。

## ✅ 已实现功能

1. **文件选择**: MP4/MOV等格式，单文件或批量模式
2. **UUID管理**: 自动生成唯一ID追踪文件
3. **上传功能**: 实时进度、策略选择、音频转录
4. **用户界面**: 模式切换、文件列表、统计信息、错误重试

## 快速开始

```bash
cd flutter_app
flutter pub get
flutter run
```

## 项目结构

```
lib/
├── main.dart              # 应用入口
├── models/                # 数据模型
├── services/              # 上传服务
├── providers/             # 状态管理
├── screens/               # 界面
└── widgets/               # 组件
```

## 使用说明

1. 配置服务器地址 (main.dart:16)
2. 选择上传模式（单文件/批量）
3. 选择处理策略
4. 添加视频文件
5. 点击上传

---

**状态**: ✅ 完成 | **平台**: Android | **日期**: 2024-11-27
