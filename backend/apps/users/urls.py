"""
用户权限模块路由
"""

from django.urls import path
from . import views

urlpatterns = [
    # 认证接口
    path('login/', views.login_view, name='login'),
    path('refresh/', views.refresh_token_view, name='refresh_token'),
    path('userinfo/', views.user_info_view, name='user_info'),
    path('password/', views.change_password_view, name='change_password'),
    
    # 用户管理
    path('system/users/', views.user_list_view, name='user_list'),
    path('system/users/create/', views.user_create_view, name='user_create'),
    path('system/users/<int:pk>/', views.user_detail_view, name='user_detail'),
    path('system/users/<int:pk>/update/', views.user_update_view, name='user_update'),
    path('system/users/<int:pk>/delete/', views.user_delete_view, name='user_delete'),
    path('system/users/<int:pk>/reset-password/', views.user_reset_password_view, name='user_reset_password'),
    
    # 角色管理
    path('system/roles/', views.role_list_view, name='role_list'),
    path('system/roles/create/', views.role_create_view, name='role_create'),
    path('system/roles/<int:pk>/', views.role_detail_view, name='role_detail'),
    path('system/roles/<int:pk>/update/', views.role_update_view, name='role_update'),
    path('system/roles/<int:pk>/delete/', views.role_delete_view, name='role_delete'),
]
