"""
自定义过滤器
"""

import django_filters
from django.db import models


class ReportWorkFilter(django_filters.FilterSet):
    """
    报工数据过滤器
    """
    start_date = django_filters.DateFilter(field_name='report_date', lookup_expr='gte')
    end_date = django_filters.DateFilter(field_name='report_date', lookup_expr='lte')
    workshop = django_filters.CharFilter(field_name='workshop', lookup_expr='exact')
    line_code = django_filters.CharFilter(field_name='line_code', lookup_expr='exact')
    product_code = django_filters.CharFilter(field_name='product_code', lookup_expr='exact')
    order_no = django_filters.CharFilter(field_name='order_no', lookup_expr='icontains')

    class Meta:
        from apps.report_work.models import ReportWork
        model = ReportWork
        fields = ['start_date', 'end_date', 'workshop', 'line_code', 'product_code', 'order_no']


class EquipmentFilter(django_filters.FilterSet):
    """
    设备数据过滤器
    """
    start_date = django_filters.DateFilter(field_name='record_date', lookup_expr='gte')
    end_date = django_filters.DateFilter(field_name='record_date', lookup_expr='lte')
    workshop = django_filters.CharFilter(field_name='workshop', lookup_expr='exact')
    status = django_filters.CharFilter(field_name='status', lookup_expr='exact')
    device_type = django_filters.CharFilter(field_name='device_type', lookup_expr='exact')

    class Meta:
        model = None
        fields = ['start_date', 'end_date', 'workshop', 'status', 'device_type']


class InventoryFilter(django_filters.FilterSet):
    """
    库存数据过滤器
    """
    warehouse = django_filters.CharFilter(field_name='warehouse', lookup_expr='exact')
    material_type = django_filters.CharFilter(field_name='material_type', lookup_expr='exact')
    material_code = django_filters.CharFilter(field_name='material_code', lookup_expr='exact')
    alert_status = django_filters.CharFilter(field_name='alert_status', lookup_expr='exact')

    class Meta:
        model = None
        fields = ['warehouse', 'material_type', 'material_code', 'alert_status']
