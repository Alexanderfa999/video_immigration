import 'package:flutter/foundation.dart';
import 'package:file_picker/file_picker.dart';
import 'package:uuid/uuid.dart';
import 'dart:io';
import '../models/video_file.dart';
import '../services/upload_service.dart';

class VideoProvider with ChangeNotifier {
  final List<VideoFile> _videos = [];
  final UploadService _uploadService;
  bool _isBatchMode = false;
  String _selectedStrategy = 'douyin_standard';
  bool _enableTranscription = false;

  VideoProvider({String? baseUrl})
      : _uploadService = UploadService(baseUrl: baseUrl ?? 'http://localhost:8000');

  List<VideoFile> get videos => List.unmodifiable(_videos);
  bool get isBatchMode => _isBatchMode;
  String get selectedStrategy => _selectedStrategy;
  bool get enableTranscription => _enableTranscription;

  int get pendingCount => _videos.where((v) => v.status == UploadStatus.pending).length;
  int get uploadingCount => _videos.where((v) => v.status == UploadStatus.uploading).length;
  int get completedCount => _videos.where((v) => v.status == UploadStatus.completed).length;
  int get failedCount => _videos.where((v) => v.status == UploadStatus.failed).length;

  void toggleBatchMode() {
    _isBatchMode = !_isBatchMode;
    notifyListeners();
  }

  void setStrategy(String strategy) {
    _selectedStrategy = strategy;
    notifyListeners();
  }

  void setEnableTranscription(bool enable) {
    _enableTranscription = enable;
    notifyListeners();
  }

  /// Pick video files
  Future<void> pickVideos() async {
    try {
      final result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['mp4', 'mov', 'avi', 'mkv'],
        allowMultiple: _isBatchMode,
      );

      if (result != null && result.files.isNotEmpty) {
        for (final file in result.files) {
          if (file.path != null) {
            final videoFile = VideoFile(
              id: const Uuid().v4(),
              name: file.name,
              path: file.path!,
              size: file.size,
              addedAt: DateTime.now(),
            );
            _videos.add(videoFile);
          }
        }
        notifyListeners();
      }
    } catch (e) {
      debugPrint('Error picking files: $e');
      rethrow;
    }
  }

  /// Remove a video from the list
  void removeVideo(String id) {
    _videos.removeWhere((v) => v.id == id);
    notifyListeners();
  }

  /// Clear all videos
  void clearAll() {
    _videos.clear();
    notifyListeners();
  }

  /// Clear completed videos
  void clearCompleted() {
    _videos.removeWhere((v) => v.status == UploadStatus.completed);
    notifyListeners();
  }

  /// Upload a single video
  Future<void> uploadVideo(String videoId) async {
    print('[VideoProvider] uploadVideo called for: $videoId');
    final index = _videos.indexWhere((v) => v.id == videoId);
    if (index == -1) {
      print('[VideoProvider] Video not found: $videoId');
      return;
    }

    final video = _videos[index];
    print('[VideoProvider] Video path: ${video.path}');
    print('[VideoProvider] Video name: ${video.name}');
    print('[VideoProvider] Enable transcription: $_enableTranscription');
    print('[VideoProvider] Selected strategy: $_selectedStrategy');

    try {
      // Update status to uploading
      print('[VideoProvider] Setting status to uploading');
      _videos[index] = video.copyWith(status: UploadStatus.uploading);
      notifyListeners();

      // Upload based on settings
      UploadResponse response;

      if (_enableTranscription) {
        print('[VideoProvider] Uploading with transcription');
        response = await _uploadService.uploadWithTranscription(
          filePath: video.path,
          strategy: _selectedStrategy,
          enableTranscription: true,
          onProgress: (progress) {
            final updatedIndex = _videos.indexWhere((v) => v.id == videoId);
            if (updatedIndex != -1) {
              _videos[updatedIndex] = _videos[updatedIndex].copyWith(
                uploadProgress: progress,
              );
              notifyListeners();
            }
          },
        );
      } else {
        print('[VideoProvider] Uploading without transcription');
        response = await _uploadService.uploadVideo(
          filePath: video.path,
          strategy: _selectedStrategy,
          onProgress: (progress) {
            final updatedIndex = _videos.indexWhere((v) => v.id == videoId);
            if (updatedIndex != -1) {
              _videos[updatedIndex] = _videos[updatedIndex].copyWith(
                uploadProgress: progress,
              );
              notifyListeners();
            }
          },
        );
      }

      print('[VideoProvider] Upload successful, task ID: ${response.taskId}');

      // Update with task ID and set to processing
      final updatedIndex = _videos.indexWhere((v) => v.id == videoId);
      if (updatedIndex != -1) {
        _videos[updatedIndex] = _videos[updatedIndex].copyWith(
          status: UploadStatus.processing,
          taskId: response.taskId,
          uploadProgress: 1.0,
        );
        notifyListeners();

        // Start polling for status
        _pollTaskStatus(videoId, response.taskId);
      }
    } catch (e) {
      print('[VideoProvider] Upload failed: $e');
      final updatedIndex = _videos.indexWhere((v) => v.id == videoId);
      if (updatedIndex != -1) {
        _videos[updatedIndex] = _videos[updatedIndex].copyWith(
          status: UploadStatus.failed,
          errorMessage: e.toString(),
        );
        notifyListeners();
      }
    }
  }

  /// Upload all pending videos
  Future<void> uploadAll() async {
    final pendingVideos = _videos.where((v) => v.status == UploadStatus.pending).toList();

    for (final video in pendingVideos) {
      await uploadVideo(video.id);
    }
  }

  /// Poll task status
  Future<void> _pollTaskStatus(String videoId, String taskId) async {
    const maxAttempts = 60;
    const pollInterval = Duration(seconds: 5);
    int attempts = 0;

    while (attempts < maxAttempts) {
      await Future.delayed(pollInterval);
      attempts++;

      try {
        final status = await _uploadService.checkStatus(taskId);
        final index = _videos.indexWhere((v) => v.id == videoId);

        if (index == -1) return;

        if (status.isDone) {
          _videos[index] = _videos[index].copyWith(
            status: UploadStatus.completed,
          );
          notifyListeners();
          return;
        } else if (status.isFailed) {
          _videos[index] = _videos[index].copyWith(
            status: UploadStatus.failed,
            errorMessage: status.error ?? 'Processing failed',
          );
          notifyListeners();
          return;
        }
      } catch (e) {
        debugPrint('Error polling status: $e');
        // Continue polling on error
      }
    }

    // Timeout
    final index = _videos.indexWhere((v) => v.id == videoId);
    if (index != -1) {
      _videos[index] = _videos[index].copyWith(
        status: UploadStatus.failed,
        errorMessage: 'Processing timeout',
      );
      notifyListeners();
    }
  }

  /// Retry failed upload
  Future<void> retryUpload(String videoId) async {
    final index = _videos.indexWhere((v) => v.id == videoId);
    if (index == -1) return;

    _videos[index] = _videos[index].copyWith(
      status: UploadStatus.pending,
      uploadProgress: 0.0,
      errorMessage: null,
    );
    notifyListeners();

    await uploadVideo(videoId);
  }
}
