"""
系统管理模块路由
"""

from django.urls import path
from apps.users import views as user_views
from .views_health import health_check

urlpatterns = [
    # 健康检查
    path('health/', health_check, name='health_check'),
    
    # 用户管理
    path('users/', user_views.user_list_view, name='user_list'),
    path('users/create/', user_views.user_create_view, name='user_create'),
    path('users/<int:pk>/', user_views.user_detail_view, name='user_detail'),
    path('users/<int:pk>/update/', user_views.user_update_view, name='user_update'),
    path('users/<int:pk>/delete/', user_views.user_delete_view, name='user_delete'),
    path('users/<int:pk>/reset-password/', user_views.user_reset_password_view, name='user_reset_password'),
    
    # 角色管理
    path('roles/', user_views.role_list_view, name='role_list'),
    path('roles/create/', user_views.role_create_view, name='role_create'),
    path('roles/<int:pk>/', user_views.role_detail_view, name='role_detail'),
    path('roles/<int:pk>/update/', user_views.role_update_view, name='role_update'),
    path('roles/<int:pk>/delete/', user_views.role_delete_view, name='role_delete'),
]
