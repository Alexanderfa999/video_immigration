import os
import shutil
import uuid
import threading
from typing import Dict

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.staticfiles import StaticFiles

from app.config import UPLOAD_DIR

# 简单的任务状态存储（内存中）
task_status: Dict[str, dict] = {}

app = FastAPI()

os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")


def process_video_sync(task_id: str, input_path: str, strategy: str):
    """同步处理视频（后台线程）"""
    try:
        task_status[task_id] = {
            "state": "PROCESSING",
            "progress": 0,
            "msg": "开始处理视频..."
        }

        # 生成输出文件路径
        file_ext = os.path.splitext(input_path)[1]
        output_path = input_path.replace(f"{task_id}{file_ext}", f"{task_id}_processed{file_ext}")

        # 导入视频处理模块
        from app.anti_detection_pipeline import create_anti_detection_pipeline

        # 更新进度：分析视频
        task_status[task_id] = {
            "state": "PROCESSING",
            "progress": 10,
            "msg": "分析视频特征..."
        }

        # 创建处理流水线
        pipeline = create_anti_detection_pipeline()

        # 更新进度：准备处理
        task_status[task_id] = {
            "state": "PROCESSING",
            "progress": 20,
            "msg": f"使用策略: {strategy}，开始处理..."
        }

        # 执行视频处理
        # 支持的策略：
        # - douyin_stealth: 隐蔽模式
        # - douyin_standard: 标准模式（默认）
        # - douyin_aggressive: 激进模式
        # - douyin_extreme: 极限模式
        # - universal_adaptive: 自适应模式

        # 如果前端传入的策略名称需要映射
        strategy_map = {
            "fast": "douyin_stealth",
            "smart": "douyin_standard",
            "deep": "douyin_aggressive"
        }

        # 使用映射后的策略，如果不在映射中则直接使用
        processing_strategy = strategy_map.get(strategy, strategy)

        # 确保策略有效，如果无效则使用默认策略
        valid_strategies = ["douyin_stealth", "douyin_standard", "douyin_aggressive",
                          "douyin_extreme", "universal_adaptive"]
        if processing_strategy not in valid_strategies:
            processing_strategy = "douyin_standard"

        # 更新进度：正在处理
        task_status[task_id] = {
            "state": "PROCESSING",
            "progress": 30,
            "msg": f"正在应用 {processing_strategy} 处理..."
        }

        # 调用处理流水线
        result = pipeline.process_with_profile(
            input_path=input_path,
            output_path=output_path,
            profile_name=processing_strategy
        )

        # 检查处理是否成功
        if result["success"]:
            task_status[task_id] = {
                "state": "SUCCESS",
                "progress": 100,
                "msg": "处理完成",
                "result": {
                    "output_path": output_path,
                    "download_url": f"/static/{os.path.basename(output_path)}",
                    "processing_time": round(result["processing_time"], 2),
                    "strategy_used": processing_strategy,
                    "output_stats": result.get("output_stats", {}),
                    "effectiveness": result.get("effectiveness_estimate", {})
                }
            }
        else:
            raise Exception("视频处理失败")

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"处理任务 {task_id} 时出错: {str(e)}")
        print(error_details)

        task_status[task_id] = {
            "state": "FAILURE",
            "progress": 0,
            "msg": f"处理失败: {str(e)}",
            "error": str(e)
        }


@app.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    strategy: str = Form("douyin_standard"),
):
    """Upload a video and process it in background.

    支持的策略：
    - fast: 极速模式
    - smart/deep: 传统模式
    - douyin_stealth/standard/aggressive/extreme: 抖音专用高级模式
    """

    task_id = str(uuid.uuid4())
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "mp4"

    input_path = os.path.join(UPLOAD_DIR, f"{task_id}.{file_ext}")

    # 保存上传的文件
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 初始化任务状态
    task_status[task_id] = {
        "state": "PENDING",
        "progress": 0,
        "msg": "Task queued"
    }

    # 在后台线程中处理
    thread = threading.Thread(
        target=process_video_sync,
        args=(task_id, input_path, strategy),
        daemon=True
    )
    thread.start()

    return {"code": 200, "task_id": task_id, "msg": "Task started"}


@app.get("/status/{task_id}")
async def get_status(task_id: str):
    """Check processing status for a given task ID."""

    if task_id not in task_status:
        return {
            "code": 404,
            "msg": "Task not found",
            "state": "UNKNOWN"
        }

    status = task_status[task_id]

    if status["state"] == "SUCCESS":
        return {
            "code": 200,
            "state": "SUCCESS",
            "progress": 100,
            "result": status.get("result", {}),
            "msg": status.get("msg", "Completed")
        }
    elif status["state"] == "FAILURE":
        return {
            "code": 500,
            "state": "FAILURE",
            "msg": status.get("msg", "Failed"),
            "error": status.get("msg", "Unknown error")
        }
    elif status["state"] == "PROCESSING":
        return {
            "code": 200,
            "state": "PROCESSING",
            "progress": status.get("progress", 0),
            "msg": status.get("msg", "Processing...")
        }
    else:  # PENDING
        return {
            "code": 200,
            "state": "PENDING",
            "progress": 0,
            "msg": "Task queued"
        }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "mode": "sync"}
