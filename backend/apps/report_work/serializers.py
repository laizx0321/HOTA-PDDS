"""
报工模块 - 序列化器
"""

from rest_framework import serializers
from .models import ReportWork


class ReportWorkSerializer(serializers.ModelSerializer):
    """报工数据序列化器（列表/详情）"""
    completion_rate = serializers.ReadOnlyField()
    defect_rate = serializers.ReadOnlyField()

    class Meta:
        model = ReportWork
        fields = [
            'id', 'order_no', 'product_code', 'product_name',
            'process_code', 'process_name', 'workshop', 'line_code',
            'plan_qty', 'actual_qty', 'defect_qty',
            'operator_id', 'operator_name', 'report_date',
            'start_time', 'end_time', 'duration', 'remark',
            'sap_sync_time', 'completion_rate', 'defect_rate',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'sap_sync_time']


class ReportWorkCreateSerializer(serializers.ModelSerializer):
    """报工数据创建/更新序列化器"""

    class Meta:
        model = ReportWork
        fields = [
            'order_no', 'product_code', 'product_name',
            'process_code', 'process_name', 'workshop', 'line_code',
            'plan_qty', 'actual_qty', 'defect_qty',
            'operator_id', 'operator_name', 'report_date',
            'start_time', 'end_time', 'duration', 'remark',
        ]


class ReportWorkStatisticsSerializer(serializers.Serializer):
    """报工统计序列化器"""
    report_date = serializers.DateField()
    total_orders = serializers.IntegerField()
    total_plan_qty = serializers.IntegerField()
    total_actual_qty = serializers.IntegerField()
    total_defect_qty = serializers.IntegerField()
    avg_completion_rate = serializers.FloatField()
    avg_defect_rate = serializers.FloatField()


class ReportWorkStatisticsByLineSerializer(serializers.Serializer):
    """按产线统计序列化器"""
    workshop = serializers.CharField()
    line_code = serializers.CharField()
    total_orders = serializers.IntegerField()
    total_plan_qty = serializers.IntegerField()
    total_actual_qty = serializers.IntegerField()
    total_defect_qty = serializers.IntegerField()
    avg_completion_rate = serializers.FloatField()
    avg_defect_rate = serializers.FloatField()


class ReportWorkStatisticsByProductSerializer(serializers.Serializer):
    """按产品统计序列化器"""
    product_code = serializers.CharField()
    product_name = serializers.CharField()
    total_orders = serializers.IntegerField()
    total_plan_qty = serializers.IntegerField()
    total_actual_qty = serializers.IntegerField()
    total_defect_qty = serializers.IntegerField()
    avg_completion_rate = serializers.FloatField()
