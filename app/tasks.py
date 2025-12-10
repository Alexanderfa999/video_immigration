from celery import Celery
import os
import subprocess
import time

from app.config import REDIS_BROKER_URL, REDIS_BACKEND_URL, UPLOAD_DIR
from app.utils import build_file_url
from app.anti_detection_pipeline import create_anti_detection_pipeline, process_video_for_douyin


celery = Celery(
    "video_tasks",
    broker=REDIS_BROKER_URL,
    backend=REDIS_BACKEND_URL,
)


@celery.task(bind=True)
def process_video_task(self, task_id: str, input_path: str, strategy: str):
    """综合视频指纹去重策略，集成高级反检测算法。

    strategy 取值约定：
    - "fast": 极速模式，仅修改元数据防止MD5碰撞
    - "smart": 智能模式，轻量级特征混淆
    - "deep": 强力模式，深度特征变换
    - "douyin_stealth": 抖音隐蔽模式，最小化可察觉变化
    - "douyin_standard": 抖音标准模式，平衡效果和质量
    - "douyin_aggressive": 抖音激进模式，强化对抗效果
    - "douyin_extreme": 抖音极限模式，最大程度反检测
    """

    output_filename = f"{task_id}_out.mp4"
    output_path = os.path.join(os.path.dirname(input_path), output_filename)

    start_time = time.time()

    try:
        # 使用高级反检测流水线处理抖音专用策略
        if strategy.startswith("douyin_"):
            intensity = strategy.replace("douyin_", "")
            result = process_video_for_douyin(input_path, output_path, intensity)

            if result["success"]:
                # 记录处理信息到自状态更新
                processing_info = {
                    "strategy": strategy,
                    "processing_time": result["processing_time"],
                    "effectiveness": result.get("effectiveness_estimate", {}),
                    "profile_used": result["profile_used"]["name"]
                }

                self.update_state(
                    state='PROCESSING',
                    meta=processing_info
                )

                # 清理输入文件
                if os.path.exists(input_path):
                    os.remove(input_path)

                return {"url": build_file_url(output_filename), "processing_info": processing_info}
            else:
                raise Exception("高级反检测处理失败")

        # 传统处理模式（兼容原有接口）
        elif strategy == "fast":
            # 极速模式：仅修改元数据
            cmd = [
                "ffmpeg", "-y", "-i", input_path,
                "-map_metadata", "-1",
                "-metadata", f"comment=dedup_fast_{task_id}_{int(time.time())}",
                "-c", "copy",
                output_path,
            ]

        elif strategy in ("smart", "deep"):
            # 使用轻量级反检测处理
            pipeline = create_anti_detection_pipeline()
            profile_name = "douyin_stealth" if strategy == "smart" else "douyin_standard"

            result = pipeline.process_with_profile(input_path, output_path, profile_name)

            if result["success"]:
                if os.path.exists(input_path):
                    os.remove(input_path)
                return {"url": build_file_url(output_filename)}
            else:
                raise Exception("智能/强力模式处理失败")

        else:
            # 未知策略，使用默认处理
            cmd = [
                "ffmpeg", "-y", "-i", input_path,
                "-c:v", "libx264", "-preset", "veryfast",
                "-c:a", "aac", "-map_metadata", "-1",
                output_path,
            ]

        # 执行传统FFmpeg命令（仅针对fast模式和fallback）
        if strategy == "fast" or strategy not in ("smart", "deep") and not strategy.startswith("douyin_"):
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            if os.path.exists(input_path):
                os.remove(input_path)

            return {"url": build_file_url(output_filename)}

    except subprocess.CalledProcessError as exc:
        raise Exception(f"FFmpeg编码失败: {exc}") from exc
    except Exception as exc:
        raise Exception(f"视频处理失败: {exc}") from exc


@celery.task(bind=True)
def analyze_video_task(self, task_id: str, input_path: str):
    """分析视频特征并推荐最佳处理策略"""

    try:
        from app.anti_detection_pipeline import analyze_and_recommend

        self.update_state(state='ANALYZING', meta={'status': '正在分析视频特征...'})

        analysis_result = analyze_and_recommend(input_path)

        return {
            "analysis": analysis_result,
            "recommendations": {
                "best_strategy": analysis_result["recommended_profile"],
                "risk_level": analysis_result["analysis"]["risk_assessment"]["level"],
                "complexity": analysis_result["analysis"]["complexity_analysis"]["overall"]
            }
        }

    except Exception as exc:
        raise Exception(f"视频分析失败: {exc}") from exc


@celery.task(bind=True)
def batch_process_task(self, task_id: str, input_directory: str, output_directory: str, strategy: str = "douyin_standard"):
    """批量处理视频文件"""

    try:
        pipeline = create_anti_detection_pipeline()

        self.update_state(state='PROCESSING', meta={'status': '开始批量处理...'})

        results = pipeline.batch_process(input_directory, output_directory, strategy)

        # 统计处理结果
        successful = len([r for r in results if r.get("success", False)])
        total = len(results)

        return {
            "total_files": total,
            "successful": successful,
            "failed": total - successful,
            "results": results,
            "success_rate": f"{(successful/total*100):.1f}%" if total > 0 else "0%"
        }

    except Exception as exc:
        raise Exception(f"批量处理失败: {exc}") from exc


@celery.task(bind=True)
def transcribe_video_task(self, task_id: str, input_path: str, whisper_model: str = "base",
                         language: str = "zh", enable_summary: bool = True):
    """
    转录视频音频为文字并生成总结

    Args:
        task_id: 任务ID
        input_path: 视频文件路径
        whisper_model: Whisper模型大小 (tiny/base/small/medium/large)
        language: 语言代码 (zh/en)
        enable_summary: 是否生成AI总结

    Returns:
        转录结果和文件路径
    """
    try:
        from app.audio_transcription import VideoTranscriptionPipeline

        self.update_state(state='TRANSCRIBING', meta={'status': '正在提取音频...'})

        # 创建输出目录
        output_dir = os.path.join(os.path.dirname(input_path), f"{task_id}_transcription")
        os.makedirs(output_dir, exist_ok=True)

        # 创建转录流水线
        pipeline = VideoTranscriptionPipeline(
            whisper_model=whisper_model,
            language=language,
            enable_summary=enable_summary
        )

        self.update_state(state='TRANSCRIBING', meta={'status': '正在转录音频为文字...'})

        # 处理视频
        result = pipeline.process(
            input_path,
            output_dir,
            export_formats=['txt', 'srt', 'json']
        )

        if result['success']:
            # 构建文件URL
            file_urls = {}
            for fmt, path in result.get('files', {}).items():
                filename = os.path.basename(path)
                file_urls[fmt] = build_file_url(f"{task_id}_transcription/{filename}")

            return {
                "success": True,
                "transcription": result.get('transcription'),
                "summary": result.get('summary'),
                "files": file_urls,
                "output_dir": output_dir
            }
        else:
            raise Exception(result.get('error', '转录失败'))

    except Exception as exc:
        raise Exception(f"视频转录失败: {exc}") from exc


@celery.task(bind=True)
def process_and_transcribe_task(self, task_id: str, input_path: str, strategy: str = "douyin_standard",
                               enable_transcription: bool = True, whisper_model: str = "base"):
    """
    综合任务：视频去重处理 + 音频转录

    先处理视频进行反查重，然后对原始视频进行转录

    Args:
        task_id: 任务ID
        input_path: 输入视频路径
        strategy: 去重策略
        enable_transcription: 是否启用转录
        whisper_model: Whisper模型

    Returns:
        处理结果和转录结果
    """
    try:
        results = {
            "processing": None,
            "transcription": None
        }

        # 1. 视频去重处理
        self.update_state(state='PROCESSING', meta={'status': '正在处理视频...'})

        output_filename = f"{task_id}_out.mp4"
        output_path = os.path.join(os.path.dirname(input_path), output_filename)

        intensity = strategy.replace("douyin_", "") if strategy.startswith("douyin_") else "standard"
        processing_result = process_video_for_douyin(input_path, output_path, intensity)

        if processing_result["success"]:
            results["processing"] = {
                "url": build_file_url(output_filename),
                "processing_info": {
                    "strategy": strategy,
                    "processing_time": processing_result["processing_time"]
                }
            }
        else:
            raise Exception("视频处理失败")

        # 2. 音频转录（对原始视频）
        if enable_transcription:
            self.update_state(state='TRANSCRIBING', meta={'status': '正在转录音频...'})

            from app.audio_transcription import VideoTranscriptionPipeline

            output_dir = os.path.join(os.path.dirname(input_path), f"{task_id}_transcription")
            os.makedirs(output_dir, exist_ok=True)

            pipeline = VideoTranscriptionPipeline(
                whisper_model=whisper_model,
                language="zh",
                enable_summary=True
            )

            transcription_result = pipeline.process(
                input_path,
                output_dir,
                export_formats=['txt', 'srt', 'json']
            )

            if transcription_result['success']:
                file_urls = {}
                for fmt, path in transcription_result.get('files', {}).items():
                    filename = os.path.basename(path)
                    file_urls[fmt] = build_file_url(f"{task_id}_transcription/{filename}")

                results["transcription"] = {
                    "text": transcription_result['transcription']['text'],
                    "summary": transcription_result.get('summary'),
                    "files": file_urls
                }

        # 清理原始输入文件
        if os.path.exists(input_path):
            os.remove(input_path)

        return results

    except Exception as exc:
        raise Exception(f"综合处理失败: {exc}") from exc
