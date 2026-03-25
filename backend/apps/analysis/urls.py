"""
数据分析模块路由
"""

from django.urls import path
from . import views

urlpatterns = [
    # 产量分析
    path('output/', views.output_analysis, name='analysis-output'),
    
    # 效率分析
    path('efficiency/', views.efficiency_analysis, name='analysis-efficiency'),
    
    # 异常分析
    path('exception/', views.exception_analysis, name='analysis-exception'),
    
    # 对比分析
    path('compare/', views.compare_analysis, name='analysis-compare'),
]
