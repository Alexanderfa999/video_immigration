import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/video_provider.dart';
import '../widgets/video_list_item.dart';

class UploadScreen extends StatefulWidget {
  const UploadScreen({super.key});

  @override
  State<UploadScreen> createState() => _UploadScreenState();
}

class _UploadScreenState extends State<UploadScreen> {
  final TextEditingController _serverUrlController = TextEditingController(
    text: 'http://localhost:8000',
  );

  @override
  void dispose() {
    _serverUrlController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('视频反查重上传'),
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: () => _showSettingsDialog(context),
          ),
        ],
      ),
      body: Consumer<VideoProvider>(
        builder: (context, provider, child) {
          return Column(
            children: [
              _buildControlPanel(context, provider),
              _buildStatistics(context, provider),
              Expanded(
                child: _buildVideoList(context, provider),
              ),
              _buildBottomActions(context, provider),
            ],
          );
        },
      ),
    );
  }

  Widget _buildControlPanel(BuildContext context, VideoProvider provider) {
    return Container(
      padding: const EdgeInsets.all(16),
      color: Colors.grey[100],
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  '上传模式',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              ),
              Switch(
                value: provider.isBatchMode,
                onChanged: (value) => provider.toggleBatchMode(),
              ),
              Text(
                provider.isBatchMode ? '批量模式' : '单文件模式',
                style: TextStyle(
                  fontWeight: FontWeight.w500,
                  color: provider.isBatchMode ? Colors.blue : Colors.grey[700],
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: DropdownButtonFormField<String>(
                  value: provider.selectedStrategy,
                  decoration: const InputDecoration(
                    labelText: '处理策略',
                    border: OutlineInputBorder(),
                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                  ),
                  items: const [
                    DropdownMenuItem(
                      value: 'douyin_stealth',
                      child: Text('抖音-隐身模式'),
                    ),
                    DropdownMenuItem(
                      value: 'douyin_standard',
                      child: Text('抖音-标准模式'),
                    ),
                    DropdownMenuItem(
                      value: 'douyin_aggressive',
                      child: Text('抖音-激进模式'),
                    ),
                    DropdownMenuItem(
                      value: 'douyin_extreme',
                      child: Text('抖音-极限模式'),
                    ),
                  ],
                  onChanged: (value) {
                    if (value != null) {
                      provider.setStrategy(value);
                    }
                  },
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Row(
                  children: [
                    Checkbox(
                      value: provider.enableTranscription,
                      onChanged: (value) {
                        provider.setEnableTranscription(value ?? false);
                      },
                    ),
                    const Expanded(
                      child: Text(
                        '启用音频转录',
                        style: TextStyle(fontSize: 14),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatistics(BuildContext context, VideoProvider provider) {
    return Container(
      padding: const EdgeInsets.all(16),
      child: Row(
        children: [
          _buildStatItem('待上传', provider.pendingCount, Colors.grey),
          _buildStatItem('上传中', provider.uploadingCount, Colors.blue),
          _buildStatItem('已完成', provider.completedCount, Colors.green),
          _buildStatItem('失败', provider.failedCount, Colors.red),
        ],
      ),
    );
  }

  Widget _buildStatItem(String label, int count, Color color) {
    return Expanded(
      child: Column(
        children: [
          Text(
            count.toString(),
            style: TextStyle(
              fontSize: 24,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
          Text(
            label,
            style: TextStyle(
              fontSize: 12,
              color: Colors.grey[600],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildVideoList(BuildContext context, VideoProvider provider) {
    if (provider.videos.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.video_library_outlined,
              size: 64,
              color: Colors.grey[400],
            ),
            const SizedBox(height: 16),
            Text(
              '还没有视频',
              style: TextStyle(
                fontSize: 16,
                color: Colors.grey[600],
              ),
            ),
            const SizedBox(height: 8),
            Text(
              '点击下方按钮添加视频文件',
              style: TextStyle(
                fontSize: 14,
                color: Colors.grey[500],
              ),
            ),
          ],
        ),
      );
    }

    return ListView.builder(
      itemCount: provider.videos.length,
      itemBuilder: (context, index) {
        final video = provider.videos[index];
        return VideoListItem(
          video: video,
          onRemove: () => provider.removeVideo(video.id),
          onRetry: () => provider.retryUpload(video.id),
        );
      },
    );
  }

  Widget _buildBottomActions(BuildContext context, VideoProvider provider) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [
          BoxShadow(
            color: Colors.grey.withOpacity(0.2),
            spreadRadius: 1,
            blurRadius: 4,
            offset: const Offset(0, -2),
          ),
        ],
      ),
      child: Row(
        children: [
          Expanded(
            child: ElevatedButton.icon(
              onPressed: () => _pickVideos(context, provider),
              icon: const Icon(Icons.add),
              label: Text(provider.isBatchMode ? '添加视频' : '选择视频'),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
              ),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: ElevatedButton.icon(
              onPressed: provider.pendingCount > 0
                  ? () => _uploadVideos(context, provider)
                  : null,
              icon: const Icon(Icons.cloud_upload),
              label: Text('上传 (${provider.pendingCount})'),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
                backgroundColor: Colors.blue,
                foregroundColor: Colors.white,
              ),
            ),
          ),
          const SizedBox(width: 12),
          PopupMenuButton<String>(
            icon: const Icon(Icons.more_vert),
            onSelected: (value) {
              switch (value) {
                case 'clear_completed':
                  provider.clearCompleted();
                  break;
                case 'clear_all':
                  _confirmClearAll(context, provider);
                  break;
              }
            },
            itemBuilder: (context) => [
              const PopupMenuItem(
                value: 'clear_completed',
                child: Row(
                  children: [
                    Icon(Icons.check_circle_outline),
                    SizedBox(width: 8),
                    Text('清除已完成'),
                  ],
                ),
              ),
              const PopupMenuItem(
                value: 'clear_all',
                child: Row(
                  children: [
                    Icon(Icons.delete_outline),
                    SizedBox(width: 8),
                    Text('清空列表'),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Future<void> _pickVideos(BuildContext context, VideoProvider provider) async {
    try {
      await provider.pickVideos();
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('选择文件失败: $e')),
        );
      }
    }
  }

  Future<void> _uploadVideos(BuildContext context, VideoProvider provider) async {
    try {
      await provider.uploadAll();
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('开始上传视频')),
        );
      }
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('上传失败: $e')),
        );
      }
    }
  }

  void _confirmClearAll(BuildContext context, VideoProvider provider) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('确认清空'),
        content: const Text('确定要清空所有视频吗？此操作不可撤销。'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('取消'),
          ),
          TextButton(
            onPressed: () {
              provider.clearAll();
              Navigator.pop(context);
            },
            child: const Text('确定'),
          ),
        ],
      ),
    );
  }

  void _showSettingsDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('服务器设置'),
        content: TextField(
          controller: _serverUrlController,
          decoration: const InputDecoration(
            labelText: '服务器地址',
            hintText: 'http://localhost:8000',
            border: OutlineInputBorder(),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('取消'),
          ),
          TextButton(
            onPressed: () {
              // TODO: Update server URL in provider
              Navigator.pop(context);
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('服务器地址已更新')),
              );
            },
            child: const Text('保存'),
          ),
        ],
      ),
    );
  }
}
