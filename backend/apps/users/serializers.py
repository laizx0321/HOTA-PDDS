"""
用户权限模块 - 序列化器
"""

from rest_framework import serializers
from .models import User, Role


class RoleSerializer(serializers.ModelSerializer):
    """角色序列化器"""
    
    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description', 'permissions', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoleListSerializer(serializers.ModelSerializer):
    """角色列表序列化器（简化版）"""
    
    class Meta:
        model = Role
        fields = ['id', 'name', 'code']


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    role_name = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'real_name', 'email', 'phone', 
            'role', 'role_name', 'workshop', 'status', 
            'is_staff', 'is_superuser', 'last_login', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'last_login', 'created_at', 'updated_at']


class UserCreateSerializer(serializers.ModelSerializer):
    """用户创建序列化器"""
    password = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['username', 'password', 'real_name', 'email', 'phone', 'role', 'workshop']
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """用户更新序列化器"""
    
    class Meta:
        model = User
        fields = ['real_name', 'email', 'phone', 'role', 'workshop', 'status']


class ResetPasswordSerializer(serializers.Serializer):
    """重置密码序列化器"""
    password = serializers.CharField(min_length=6)


class UserInfoSerializer(serializers.ModelSerializer):
    """当前用户信息序列化器"""
    role_name = serializers.CharField(source='role.name', read_only=True)
    permissions = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'real_name', 'email', 'phone', 'role', 'role_name', 'workshop', 'permissions']
    
    def get_permissions(self, obj):
        return obj.permissions_list
