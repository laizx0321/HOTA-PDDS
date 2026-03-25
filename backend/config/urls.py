"""
和泰生产数据显示系统 - 主路由配置
"""

from django.contrib import admin
from django.urls import path, include
from apps.system.views_health import health_check

urlpatterns = [
    path('admin/', admin.site.urls),
    # 健康检查
    path('api/v1/health/', health_check, name='health_check'),
    # API路由
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/basics/', include('apps.basics.urls')),
    path('api/v1/report-work/', include('apps.report_work.urls')),
    path('api/v1/equipment/', include('apps.equipment.urls')),
    path('api/v1/inventory/', include('apps.inventory.urls')),
    path('api/v1/analysis/', include('apps.analysis.urls')),
    path('api/v1/sync/', include('apps.sync.urls')),
    path('api/v1/system/', include('apps.system.urls')),
]
