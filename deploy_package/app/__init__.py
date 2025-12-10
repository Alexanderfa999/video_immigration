# 条件导入 - 只在需要API时导入
try:
    from .api import app
    __all__ = ["app"]
except ImportError:
    # 如果fastapi未安装，跳过API导入
    __all__ = []

