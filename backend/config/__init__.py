"""
Django项目初始化
"""

# 配置PyMySQL作为MySQL驱动
import pymysql
pymysql.install_as_MySQLdb()

# 确保Celery app在Django启动时被加载
from .celery import app as celery_app

__all__ = ('celery_app',)
