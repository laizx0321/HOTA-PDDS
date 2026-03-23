"""
系统管理模块路由
"""

from django.urls import path
from .views_health import health_check

urlpatterns = [
    path('health/', health_check, name='health_check'),
]
