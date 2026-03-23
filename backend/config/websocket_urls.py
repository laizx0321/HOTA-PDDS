"""
WebSocket路由配置
"""

from channels.routing import URLRouter
from django.urls import path

# WebSocket路由将在各模块创建后添加
# 示例：
# from apps.equipment.consumers import EquipmentStatusConsumer
# websocket_urlpatterns = [
#     path('ws/equipment/status/', EquipmentStatusConsumer.as_asgi()),
# ]

websocket_urlpatterns = []
