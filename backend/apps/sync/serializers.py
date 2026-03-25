"""
同步管理模块 - 序列化器
"""

from rest_framework import serializers
from .models import SyncLog


class SyncLogSerializer(serializers.ModelSerializer):
    """同步日志序列化器"""
    task_display = serializers.CharField(source='get_task_name_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = SyncLog
        fields = [
            'id', 'task_name', 'task_display', 'status', 'status_display',
            'total_count', 'success_count', 'fail_count', 'duration',
            'error_msg', 'date_from', 'date_to', 'created_at',
        ]
        read_only_fields = fields


class SyncTriggerSerializer(serializers.Serializer):
    """手动触发同步请求序列化器"""
    date_from = serializers.DateField(required=False, help_text='数据起始日期')
    date_to = serializers.DateField(required=False, help_text='数据结束日期')


class SyncConfigSerializer(serializers.Serializer):
    """同步配置序列化器"""
    report_work_interval = serializers.IntegerField(
        min_value=30, max_value=3600, default=60,
        help_text='报工同步间隔(秒)'
    )
    equipment_interval = serializers.IntegerField(
        min_value=30, max_value=3600, default=60,
        help_text='设备同步间隔(秒)'
    )
    inventory_interval = serializers.IntegerField(
        min_value=60, max_value=7200, default=300,
        help_text='库存同步间隔(秒)'
    )
    client_type = serializers.ChoiceField(
        choices=['mock', 'rfc'], default='mock',
        help_text='SAP客户端类型'
    )


class SyncStatusSerializer(serializers.Serializer):
    """同步状态序列化器"""
    task_name = serializers.CharField()
    task_display = serializers.CharField()
    last_run = serializers.DateTimeField(allow_null=True)
    last_status = serializers.CharField(allow_null=True)
    last_duration = serializers.IntegerField(allow_null=True)
    last_count = serializers.IntegerField(allow_null=True)
