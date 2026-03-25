"""
用户权限模块 - 视图

提供JWT认证、用户管理、角色管理接口
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q

from .models import User, Role
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    RoleSerializer, RoleListSerializer, ResetPasswordSerializer,
    UserInfoSerializer
)


def wrap_response(data, code=200, message='success'):
    """统一响应格式"""
    return Response({
        'code': code,
        'message': message,
        'data': data,
    })


def paginate_queryset(queryset, request, serializer_class):
    """分页处理"""
    page = int(request.query_params.get('page', 1))
    page_size = int(request.query_params.get('page_size', 20))
    
    total = queryset.count()
    start = (page - 1) * page_size
    end = start + page_size
    
    items = queryset[start:end]
    serializer = serializer_class(items, many=True)
    
    return {
        'count': total,
        'page': page,
        'page_size': page_size,
        'results': serializer.data,
    }


# ==================== 认证接口 ====================

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    用户登录，返回JWT token
    
    POST /api/v1/auth/login/
    Body: {"username": "admin", "password": "admin123"}
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return wrap_response(None, code=400, message='用户名和密码不能为空')
    
    user = authenticate(username=username, password=password)
    
    if user is None:
        return wrap_response(None, code=401, message='用户名或密码错误')
    
    if not user.status:
        return wrap_response(None, code=403, message='账号已被禁用')
    
    refresh = RefreshToken.for_user(user)
    
    return wrap_response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token_view(request):
    """
    刷新JWT token
    
    POST /api/v1/auth/refresh/
    Body: {"refresh": "xxx"}
    """
    refresh_token = request.data.get('refresh')
    
    if not refresh_token:
        return wrap_response(None, code=400, message='refresh token不能为空')
    
    try:
        refresh = RefreshToken(refresh_token)
        return wrap_response({
            'access': str(refresh.access_token),
        })
    except Exception:
        return wrap_response(None, code=401, message='refresh token无效')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info_view(request):
    """
    获取当前用户信息
    
    GET /api/v1/auth/userinfo/
    """
    serializer = UserInfoSerializer(request.user)
    return wrap_response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """
    修改密码
    
    POST /api/v1/auth/password/
    Body: {"old_password": "xxx", "new_password": "xxx"}
    """
    old_password = request.data.get('old_password')
    new_password = request.data.get('new_password')
    
    if not old_password or not new_password:
        return wrap_response(None, code=400, message='旧密码和新密码不能为空')
    
    if not request.user.check_password(old_password):
        return wrap_response(None, code=400, message='旧密码错误')
    
    if len(new_password) < 6:
        return wrap_response(None, code=400, message='新密码长度不能少于6位')
    
    request.user.set_password(new_password)
    request.user.save()
    
    return wrap_response(None, message='密码修改成功')


# ==================== 用户管理接口 ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_list_view(request):
    """
    用户列表
    
    GET /api/v1/system/users/
    Query Params:
        - page: 页码
        - page_size: 每页数量
        - keyword: 搜索关键词（用户名/姓名）
        - status: 状态筛选
    """
    queryset = User.objects.select_related('role').all().order_by('-created_at')
    
    keyword = request.query_params.get('keyword')
    if keyword:
        queryset = queryset.filter(
            Q(username__icontains=keyword) | 
            Q(real_name__icontains=keyword)
        )
    
    status_filter = request.query_params.get('status')
    if status_filter is not None:
        queryset = queryset.filter(status=status_filter == 'true')
    
    data = paginate_queryset(queryset, request, UserSerializer)
    return wrap_response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_create_view(request):
    """
    创建用户
    
    POST /api/v1/system/users/create/
    Body: {"username": "xxx", "password": "xxx", "real_name": "xxx", "role": 1, ...}
    """
    serializer = UserCreateSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return wrap_response(UserSerializer(user).data, code=201, message='创建成功')
    return wrap_response(serializer.errors, code=400, message='创建失败')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_detail_view(request, pk):
    """
    用户详情
    
    GET /api/v1/system/users/{id}/
    """
    try:
        user = User.objects.select_related('role').get(pk=pk)
    except User.DoesNotExist:
        return wrap_response(None, code=404, message='用户不存在')
    
    serializer = UserSerializer(user)
    return wrap_response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_update_view(request, pk):
    """
    更新用户
    
    POST /api/v1/system/users/{id}/update/
    Body: {"real_name": "xxx", "role": 1, ...}
    """
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return wrap_response(None, code=404, message='用户不存在')
    
    serializer = UserUpdateSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return wrap_response(UserSerializer(user).data, message='更新成功')
    return wrap_response(serializer.errors, code=400, message='更新失败')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_delete_view(request, pk):
    """
    删除用户
    
    POST /api/v1/system/users/{id}/delete/
    """
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return wrap_response(None, code=404, message='用户不存在')
    
    if user.is_superuser:
        return wrap_response(None, code=400, message='不能删除超级管理员')
    
    user.delete()
    return wrap_response(None, message='删除成功')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_reset_password_view(request, pk):
    """
    重置用户密码
    
    POST /api/v1/system/users/{id}/reset-password/
    Body: {"password": "xxx"}
    """
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return wrap_response(None, code=404, message='用户不存在')
    
    serializer = ResetPasswordSerializer(data=request.data)
    if serializer.is_valid():
        user.set_password(serializer.validated_data['password'])
        user.save()
        return wrap_response(None, message='密码重置成功')
    return wrap_response(serializer.errors, code=400, message='密码重置失败')


# ==================== 角色管理接口 ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def role_list_view(request):
    """
    角色列表
    
    GET /api/v1/system/roles/
    """
    queryset = Role.objects.all().order_by('-created_at')
    serializer = RoleSerializer(queryset, many=True)
    return wrap_response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def role_create_view(request):
    """
    创建角色
    
    POST /api/v1/system/roles/create/
    Body: {"name": "xxx", "code": "xxx", "permissions": ["xxx"], ...}
    """
    serializer = RoleSerializer(data=request.data)
    if serializer.is_valid():
        role = serializer.save()
        return wrap_response(RoleSerializer(role).data, code=201, message='创建成功')
    return wrap_response(serializer.errors, code=400, message='创建失败')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def role_detail_view(request, pk):
    """
    角色详情
    
    GET /api/v1/system/roles/{id}/
    """
    try:
        role = Role.objects.get(pk=pk)
    except Role.DoesNotExist:
        return wrap_response(None, code=404, message='角色不存在')
    
    serializer = RoleSerializer(role)
    return wrap_response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def role_update_view(request, pk):
    """
    更新角色
    
    POST /api/v1/system/roles/{id}/update/
    Body: {"name": "xxx", "permissions": ["xxx"], ...}
    """
    try:
        role = Role.objects.get(pk=pk)
    except Role.DoesNotExist:
        return wrap_response(None, code=404, message='角色不存在')
    
    serializer = RoleSerializer(role, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return wrap_response(RoleSerializer(role).data, message='更新成功')
    return wrap_response(serializer.errors, code=400, message='更新失败')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def role_delete_view(request, pk):
    """
    删除角色
    
    POST /api/v1/system/roles/{id}/delete/
    """
    try:
        role = Role.objects.get(pk=pk)
    except Role.DoesNotExist:
        return wrap_response(None, code=404, message='角色不存在')
    
    # 检查是否有用户使用该角色
    user_count = User.objects.filter(role=role).count()
    if user_count > 0:
        return wrap_response(None, code=400, message=f'该角色下还有{user_count}个用户，不能删除')
    
    role.delete()
    return wrap_response(None, message='删除成功')
