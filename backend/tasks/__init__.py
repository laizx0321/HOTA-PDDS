"""
Celery 任务模块

确保任务被正确注册
"""

# 导入任务模块，使 Celery 能够自动发现任务
from . import sync_sap
from . import data_clean
