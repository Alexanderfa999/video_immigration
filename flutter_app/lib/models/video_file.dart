class VideoFile {
  final String id;
  final String name;
  final String path;
  final int size;
  final DateTime addedAt;
  UploadStatus status;
  double uploadProgress;
  String? taskId;
  String? errorMessage;

  VideoFile({
    required this.id,
    required this.name,
    required this.path,
    required this.size,
    required this.addedAt,
    this.status = UploadStatus.pending,
    this.uploadProgress = 0.0,
    this.taskId,
    this.errorMessage,
  });

  String get sizeInMB => (size / (1024 * 1024)).toStringAsFixed(2);

  VideoFile copyWith({
    String? id,
    String? name,
    String? path,
    int? size,
    DateTime? addedAt,
    UploadStatus? status,
    double? uploadProgress,
    String? taskId,
    String? errorMessage,
  }) {
    return VideoFile(
      id: id ?? this.id,
      name: name ?? this.name,
      path: path ?? this.path,
      size: size ?? this.size,
      addedAt: addedAt ?? this.addedAt,
      status: status ?? this.status,
      uploadProgress: uploadProgress ?? this.uploadProgress,
      taskId: taskId ?? this.taskId,
      errorMessage: errorMessage ?? this.errorMessage,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'path': path,
      'size': size,
      'addedAt': addedAt.toIso8601String(),
      'status': status.toString(),
      'uploadProgress': uploadProgress,
      'taskId': taskId,
      'errorMessage': errorMessage,
    };
  }
}

enum UploadStatus {
  pending,
  uploading,
  processing,
  completed,
  failed,
}

extension UploadStatusExtension on UploadStatus {
  String get displayName {
    switch (this) {
      case UploadStatus.pending:
        return '等待上传';
      case UploadStatus.uploading:
        return '上传中';
      case UploadStatus.processing:
        return '处理中';
      case UploadStatus.completed:
        return '已完成';
      case UploadStatus.failed:
        return '失败';
    }
  }
}
