import os
import shutil
import uuid

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.staticfiles import StaticFiles

from app.config import UPLOAD_DIR
from app.tasks import (
    celery,
    process_video_task,
    analyze_video_task,
    batch_process_task,
    transcribe_video_task,
    process_and_transcribe_task
)


app = FastAPI()


os.makedirs(UPLOAD_DIR, exist_ok=True)


app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")


@app.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    strategy: str = Form("douyin_standard"),
):
    """Upload a video and enqueue an async processing task.

    支持的策略：
    - fast: 极速模式
    - smart/deep: 传统模式
    - douyin_stealth/standard/aggressive/extreme: 抖音专用高级模式
    """

    task_id = str(uuid.uuid4())
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "mp4"

    input_path = os.path.join(UPLOAD_DIR, f"{task_id}.{file_ext}")

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    process_video_task.apply_async(args=[task_id, input_path, strategy], task_id=task_id)

    return {"code": 200, "task_id": task_id, "msg": "Task started"}


@app.get("/status/{task_id}")
async def get_status(task_id: str):
    """Check processing status for a given task ID."""

    res = celery.AsyncResult(task_id)

    if res.state == "SUCCESS":
        result = res.result
        if isinstance(result, dict) and "url" in result:
            response = {"status": "done", "url": result["url"]}
            # 添加处理信息（如果有）
            if "processing_info" in result:
                response["processing_info"] = result["processing_info"]
            return response
        return {"status": "done", "result": result}

    if res.state == "FAILURE":
        return {"status": "error", "msg": str(res.info)}

    if res.state == "PROCESSING":
        meta = res.info if res.info else {}
        return {"status": "processing", "meta": meta}

    if res.state == "ANALYZING":
        meta = res.info if res.info else {}
        return {"status": "analyzing", "meta": meta}

    return {"status": "pending"}


@app.post("/analyze")
async def analyze_video(
    file: UploadFile = File(...),
):
    """分析视频特征并推荐最佳处理策略"""

    task_id = str(uuid.uuid4())
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "mp4"

    input_path = os.path.join(UPLOAD_DIR, f"{task_id}.{file_ext}")

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    analyze_video_task.apply_async(args=[task_id, input_path], task_id=task_id)

    return {"code": 200, "task_id": task_id, "msg": "Analysis started"}


@app.get("/profiles")
async def get_processing_profiles():
    """获取所有可用的处理配置"""
    from app.anti_detection_pipeline import create_anti_detection_pipeline

    pipeline = create_anti_detection_pipeline()
    profiles = pipeline.get_profile_comparison()

    return {"code": 200, "profiles": profiles}


@app.post("/batch_upload")
async def batch_upload(
    files: list[UploadFile] = File(...),
    strategy: str = Form("douyin_standard")
):
    """批量上传并处理视频文件"""

    task_id = str(uuid.uuid4())
    input_dir = os.path.join(UPLOAD_DIR, f"batch_{task_id}")
    output_dir = os.path.join(UPLOAD_DIR, f"batch_{task_id}_out")

    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    # 保存所有上传的文件
    for file in files:
        file_path = os.path.join(input_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

    # 启动批处理任务
    batch_process_task.apply_async(
        args=[task_id, input_dir, output_dir, strategy],
        task_id=task_id
    )

    return {
        "code": 200,
        "task_id": task_id,
        "msg": f"Batch processing started for {len(files)} files"
    }


@app.get("/strategies")
async def get_strategies():
    """获取所有可用的处理策略"""
    strategies = {
        "legacy": {
            "fast": "极速模式 - 仅修改元数据，秒级处理",
            "smart": "智能模式 - 轻量级特征混淆",
            "deep": "强力模式 - 深度特征变换"
        },
        "advanced": {
            "douyin_stealth": "抖音隐蔽模式 - 最小化可察觉变化，保持99%质量",
            "douyin_standard": "抖音标准模式 - 平衡效果和质量，95-97%质量保持",
            "douyin_aggressive": "抖音激进模式 - 强化对抗效果，88-94%质量保持",
            "douyin_extreme": "抖音极限模式 - 最大程度反检测，80-87%质量保持"
        }
    }

    return {"code": 200, "strategies": strategies}


@app.post("/transcribe")
async def transcribe_video(
    file: UploadFile = File(...),
    whisper_model: str = Form("base"),
    language: str = Form("zh"),
    enable_summary: bool = Form(True)
):
    """
    转录视频音频为文字

    Args:
        file: 视频文件
        whisper_model: Whisper模型大小 (tiny/base/small/medium/large)
        language: 语言代码 (zh/en)
        enable_summary: 是否生成AI总结

    Returns:
        任务ID
    """
    task_id = str(uuid.uuid4())
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "mp4"
    input_path = os.path.join(UPLOAD_DIR, f"{task_id}.{file_ext}")

    # 保存上传的文件
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 启动转录任务
    transcribe_video_task.apply_async(
        args=[task_id, input_path, whisper_model, language, enable_summary],
        task_id=task_id
    )

    return {
        "code": 200,
        "task_id": task_id,
        "msg": "Transcription task started"
    }


@app.post("/process_with_transcription")
async def process_with_transcription(
    file: UploadFile = File(...),
    strategy: str = Form("douyin_standard"),
    enable_transcription: bool = Form(True),
    whisper_model: str = Form("base")
):
    """
    综合处理：视频去重 + 音频转录

    Args:
        file: 视频文件
        strategy: 去重策略
        enable_transcription: 是否启用转录
        whisper_model: Whisper模型大小

    Returns:
        任务ID
    """
    task_id = str(uuid.uuid4())
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "mp4"
    input_path = os.path.join(UPLOAD_DIR, f"{task_id}.{file_ext}")

    # 保存上传的文件
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 启动综合处理任务
    process_and_transcribe_task.apply_async(
        args=[task_id, input_path, strategy, enable_transcription, whisper_model],
        task_id=task_id
    )

    return {
        "code": 200,
        "task_id": task_id,
        "msg": "Processing and transcription task started"
    }


@app.get("/transcription_status/{task_id}")
async def get_transcription_status(task_id: str):
    """查询转录任务状态"""
    res = celery.AsyncResult(task_id)

    if res.state == "SUCCESS":
        result = res.result
        return {"status": "done", "result": result}

    if res.state == "FAILURE":
        return {"status": "error", "msg": str(res.info)}

    if res.state == "TRANSCRIBING":
        meta = res.info if res.info else {}
        return {"status": "transcribing", "meta": meta}

    return {"status": "pending"}

