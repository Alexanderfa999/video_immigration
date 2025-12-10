import 'package:flutter/material.dart';
import '../models/video_file.dart';

class VideoListItem extends Widget {
  final VideoFile video;
  final VoidCallback? onRemove;
  final VoidCallback? onRetry;

  const VideoListItem({
    super.key,
    required this.video,
    this.onRemove,
    this.onRetry,
  });

  @override
  Element createElement() => _VideoListItemElement(this);
}

class _VideoListItemElement extends ComponentElement {
  _VideoListItemElement(VideoListItem super.widget);

  @override
  VideoListItem get widget => super.widget as VideoListItem;

  @override
  Widget build() {
    final video = widget.video;

    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                _buildStatusIcon(video.status),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        video.name,
                        style: const TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w500,
                        ),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                      const SizedBox(height: 4),
                      Row(
                        children: [
                          Text(
                            '${video.sizeInMB} MB',
                            style: TextStyle(
                              fontSize: 12,
                              color: Colors.grey[600],
                            ),
                          ),
                          const SizedBox(width: 8),
                          Text(
                            '•',
                            style: TextStyle(color: Colors.grey[600]),
                          ),
                          const SizedBox(width: 8),
                          Text(
                            video.status.displayName,
                            style: TextStyle(
                              fontSize: 12,
                              color: _getStatusColor(video.status),
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                if (video.status == UploadStatus.failed && widget.onRetry != null)
                  IconButton(
                    icon: const Icon(Icons.refresh),
                    onPressed: widget.onRetry,
                    tooltip: '重试',
                  ),
                if (video.status == UploadStatus.pending && widget.onRemove != null)
                  IconButton(
                    icon: const Icon(Icons.close),
                    onPressed: widget.onRemove,
                    tooltip: '移除',
                  ),
              ],
            ),
            if (video.status == UploadStatus.uploading)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    LinearProgressIndicator(
                      value: video.uploadProgress,
                    ),
                    const SizedBox(height: 4),
                    Text(
                      '${(video.uploadProgress * 100).toStringAsFixed(0)}%',
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.grey[600],
                      ),
                    ),
                  ],
                ),
              ),
            if (video.errorMessage != null)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text(
                  video.errorMessage!,
                  style: const TextStyle(
                    fontSize: 12,
                    color: Colors.red,
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
            if (video.taskId != null)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text(
                  'ID: ${video.taskId}',
                  style: TextStyle(
                    fontSize: 10,
                    color: Colors.grey[500],
                    fontFamily: 'monospace',
                  ),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatusIcon(UploadStatus status) {
    IconData icon;
    Color color;

    switch (status) {
      case UploadStatus.pending:
        icon = Icons.schedule;
        color = Colors.grey;
        break;
      case UploadStatus.uploading:
        icon = Icons.cloud_upload;
        color = Colors.blue;
        break;
      case UploadStatus.processing:
        icon = Icons.hourglass_empty;
        color = Colors.orange;
        break;
      case UploadStatus.completed:
        icon = Icons.check_circle;
        color = Colors.green;
        break;
      case UploadStatus.failed:
        icon = Icons.error;
        color = Colors.red;
        break;
    }

    return Icon(icon, color: color, size: 32);
  }

  Color _getStatusColor(UploadStatus status) {
    switch (status) {
      case UploadStatus.pending:
        return Colors.grey;
      case UploadStatus.uploading:
        return Colors.blue;
      case UploadStatus.processing:
        return Colors.orange;
      case UploadStatus.completed:
        return Colors.green;
      case UploadStatus.failed:
        return Colors.red;
    }
  }
}
