import 'dart:io';
import 'package:dio/dio.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class UploadService {
  final String baseUrl;
  final Dio _dio;

  UploadService({this.baseUrl = 'http://localhost:8000'}) : _dio = Dio() {
    _dio.options.baseUrl = baseUrl;
    _dio.options.connectTimeout = const Duration(seconds: 30);
    _dio.options.receiveTimeout = const Duration(minutes: 10);
  }

  /// Upload video for deduplication processing
  Future<UploadResponse> uploadVideo({
    required String filePath,
    String strategy = 'douyin_standard',
    Function(double)? onProgress,
  }) async {
    try {
      print('[UploadService] Starting upload for: $filePath');
      print('[UploadService] Base URL: $baseUrl');
      print('[UploadService] Strategy: $strategy');

      final file = File(filePath);
      if (!await file.exists()) {
        throw Exception('File does not exist: $filePath');
      }

      final fileSize = await file.length();
      print('[UploadService] File size: $fileSize bytes');

      final fileName = file.path.split('/').last;
      print('[UploadService] File name: $fileName');

      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          filePath,
          filename: fileName,
        ),
        'strategy': strategy,
      });

      print('[UploadService] Sending POST to: $baseUrl/upload');
      final response = await _dio.post(
        '/upload',
        data: formData,
        onSendProgress: (sent, total) {
          print('[UploadService] Progress: $sent/$total');
          if (onProgress != null && total > 0) {
            onProgress(sent / total);
          }
        },
      );

      print('[UploadService] Response status: ${response.statusCode}');
      print('[UploadService] Response data: ${response.data}');

      if (response.statusCode == 200) {
        return UploadResponse.fromJson(response.data);
      } else {
        throw Exception('Upload failed: ${response.statusCode}');
      }
    } on DioException catch (e) {
      print('[UploadService] DioException: ${e.type}');
      print('[UploadService] Error message: ${e.message}');
      print('[UploadService] Error response: ${e.response?.data}');
      throw Exception('Network error: ${e.message}');
    } catch (e) {
      print('[UploadService] Exception: $e');
      throw Exception('Upload failed: $e');
    }
  }

  /// Upload video for transcription
  Future<UploadResponse> uploadForTranscription({
    required String filePath,
    String whisperModel = 'base',
    String language = 'zh',
    bool enableSummary = true,
    Function(double)? onProgress,
  }) async {
    try {
      final file = File(filePath);
      final fileName = file.path.split('/').last;

      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          filePath,
          filename: fileName,
        ),
        'whisper_model': whisperModel,
        'language': language,
        'enable_summary': enableSummary,
      });

      final response = await _dio.post(
        '/transcribe',
        data: formData,
        onSendProgress: (sent, total) {
          if (onProgress != null && total > 0) {
            onProgress(sent / total);
          }
        },
      );

      if (response.statusCode == 200) {
        return UploadResponse.fromJson(response.data);
      } else {
        throw Exception('Upload failed: ${response.statusCode}');
      }
    } on DioException catch (e) {
      throw Exception('Network error: ${e.message}');
    } catch (e) {
      throw Exception('Upload failed: $e');
    }
  }

  /// Upload video for combined processing (dedup + transcription)
  Future<UploadResponse> uploadWithTranscription({
    required String filePath,
    String strategy = 'douyin_standard',
    bool enableTranscription = true,
    String whisperModel = 'base',
    Function(double)? onProgress,
  }) async {
    try {
      final file = File(filePath);
      final fileName = file.path.split('/').last;

      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          filePath,
          filename: fileName,
        ),
        'strategy': strategy,
        'enable_transcription': enableTranscription,
        'whisper_model': whisperModel,
      });

      final response = await _dio.post(
        '/process_with_transcription',
        data: formData,
        onSendProgress: (sent, total) {
          if (onProgress != null && total > 0) {
            onProgress(sent / total);
          }
        },
      );

      if (response.statusCode == 200) {
        return UploadResponse.fromJson(response.data);
      } else {
        throw Exception('Upload failed: ${response.statusCode}');
      }
    } on DioException catch (e) {
      throw Exception('Network error: ${e.message}');
    } catch (e) {
      throw Exception('Upload failed: $e');
    }
  }

  /// Check task status
  Future<TaskStatus> checkStatus(String taskId) async {
    try {
      final response = await _dio.get('/status/$taskId');

      if (response.statusCode == 200) {
        return TaskStatus.fromJson(response.data);
      } else {
        throw Exception('Status check failed: ${response.statusCode}');
      }
    } on DioException catch (e) {
      throw Exception('Network error: ${e.message}');
    } catch (e) {
      throw Exception('Status check failed: $e');
    }
  }

  /// Get available processing strategies
  Future<List<Strategy>> getStrategies() async {
    try {
      final response = await _dio.get('/strategies');

      if (response.statusCode == 200) {
        final List<dynamic> data = response.data['strategies'];
        return data.map((json) => Strategy.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load strategies: ${response.statusCode}');
      }
    } on DioException catch (e) {
      throw Exception('Network error: ${e.message}');
    } catch (e) {
      throw Exception('Failed to load strategies: $e');
    }
  }
}

class UploadResponse {
  final int code;
  final String taskId;
  final String message;

  UploadResponse({
    required this.code,
    required this.taskId,
    required this.message,
  });

  factory UploadResponse.fromJson(Map<String, dynamic> json) {
    return UploadResponse(
      code: json['code'] ?? 200,
      taskId: json['task_id'] ?? '',
      message: json['msg'] ?? json['message'] ?? '',
    );
  }
}

class TaskStatus {
  final String status;
  final String? url;
  final Map<String, dynamic>? transcription;
  final String? error;

  TaskStatus({
    required this.status,
    this.url,
    this.transcription,
    this.error,
  });

  factory TaskStatus.fromJson(Map<String, dynamic> json) {
    return TaskStatus(
      status: json['status'] ?? 'unknown',
      url: json['url'],
      transcription: json['transcription'],
      error: json['error'],
    );
  }

  bool get isDone => status == 'done' || status == 'SUCCESS';
  bool get isFailed => status == 'failed' || status == 'FAILURE';
  bool get isProcessing => status == 'processing' || status == 'PENDING';
}

class Strategy {
  final String id;
  final String name;
  final String description;

  Strategy({
    required this.id,
    required this.name,
    required this.description,
  });

  factory Strategy.fromJson(Map<String, dynamic> json) {
    return Strategy(
      id: json['id'] ?? '',
      name: json['name'] ?? '',
      description: json['description'] ?? '',
    );
  }
}
