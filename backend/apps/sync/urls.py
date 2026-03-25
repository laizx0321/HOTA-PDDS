"""
同步管理模块 - 路由
"""

from django.urls import path
from . import views

urlpatterns = [
    path('report-work/', views.sync_report_work, name='sync-report-work'),
    path('equipment/', views.sync_equipment, name='sync-equipment'),
    path('inventory/', views.sync_inventory, name='sync-inventory'),
    path('status/', views.sync_status, name='sync-status'),
    path('logs/', views.SyncLogListView.as_view(), name='sync-logs'),
    path('config/', views.sync_config, name='sync-config'),
]
