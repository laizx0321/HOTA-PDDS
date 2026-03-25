"""
报工模块 - 视图
"""

from django.db.models import Sum, Count, Avg, F, Q, Case, When, FloatField, Value
from django.db.models.functions import Coalesce
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import OrderingFilter

from utils.pagination import StandardResultsSetPagination
from utils.filters import ReportWorkFilter
from utils.export import export_to_excel

from .models import ReportWork
from .serializers import (
    ReportWorkSerializer,
    ReportWorkCreateSerializer,
)


def wrap_response(data, code=200, message='success'):
    """统一响应格式"""
    return Response({
        'code': code,
        'message': message,
        'data': data,
    })


class ReportWorkViewSet(viewsets.ModelViewSet):
    """报工数据视图集"""
    queryset = ReportWork.objects.all().order_by('-report_date', '-created_at')
    pagination_class = StandardResultsSetPagination
    filter_class = ReportWorkFilter
    filter_backends = [OrderingFilter]
    ordering_fields = ['report_date', 'workshop', 'line_code', 'actual_qty', 'completion_rate']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ReportWorkCreateSerializer
        return ReportWorkSerializer

    def list(self, request, *args, **kwargs):
        """报工数据列表"""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return wrap_response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        """报工数据详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return wrap_response(serializer.data)

    def create(self, request, *args, **kwargs):
        """创建报工数据"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return wrap_response(serializer.data, code=201, message='创建成功')

    def update(self, request, *args, **kwargs):
        """更新报工数据"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return wrap_response(serializer.data, message='更新成功')

    def destroy(self, request, *args, **kwargs):
        """删除报工数据"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return wrap_response(None, message='删除成功')

    def _get_filtered_queryset(self, request):
        """获取过滤后的查询集"""
        queryset = self.get_queryset()
        filterset = ReportWorkFilter(request.query_params, queryset=queryset)
        return filterset.qs

    @action(detail=False, methods=['get'], url_path='statistics')
    def statistics(self, request):
        """报工统计 - 按日期聚合"""
        queryset = self._get_filtered_queryset(request)
        queryset = queryset.values('report_date').annotate(
            total_orders=Count('id'),
            total_plan_qty=Coalesce(Sum('plan_qty'), 0),
            total_actual_qty=Coalesce(Sum('actual_qty'), 0),
            total_defect_qty=Coalesce(Sum('defect_qty'), 0),
            avg_completion_rate=Case(
                When(total_plan_qty=0, then=Value(0.0)),
                default=F('total_actual_qty') * 100.0 / F('total_plan_qty'),
                output_field=FloatField(),
            ),
            avg_defect_rate=Case(
                When(total_actual_qty=0, then=Value(0.0)),
                default=F('total_defect_qty') * 100.0 / F('total_actual_qty'),
                output_field=FloatField(),
            ),
        ).order_by('-report_date')

        # 分页
        page = self.paginate_queryset(list(queryset))
        if page is not None:
            for item in page:
                item['avg_completion_rate'] = round(item['avg_completion_rate'], 2)
                item['avg_defect_rate'] = round(item['avg_defect_rate'], 2)
            return self.get_paginated_response(page)

        data = list(queryset)
        for item in data:
            item['avg_completion_rate'] = round(item['avg_completion_rate'], 2)
            item['avg_defect_rate'] = round(item['avg_defect_rate'], 2)
        return wrap_response(data)

    @action(detail=False, methods=['get'], url_path='statistics/by-line')
    def statistics_by_line(self, request):
        """报工统计 - 按产线聚合"""
        queryset = self._get_filtered_queryset(request)
        queryset = queryset.values('workshop', 'line_code').annotate(
            total_orders=Count('id'),
            total_plan_qty=Coalesce(Sum('plan_qty'), 0),
            total_actual_qty=Coalesce(Sum('actual_qty'), 0),
            total_defect_qty=Coalesce(Sum('defect_qty'), 0),
            avg_completion_rate=Case(
                When(total_plan_qty__isnull=True, then=Value(0.0)),
                default=F('total_actual_qty') * 100.0 / F('total_plan_qty'),
                output_field=FloatField(),
            ),
            avg_defect_rate=Case(
                When(total_actual_qty__isnull=True, then=Value(0.0)),
                default=F('total_defect_qty') * 100.0 / F('total_actual_qty'),
                output_field=FloatField(),
            ),
        ).order_by('workshop', 'line_code')

        data = list(queryset)
        for item in data:
            item['avg_completion_rate'] = round(
                item['avg_completion_rate'] if item['avg_completion_rate'] else 0, 2
            )
            item['avg_defect_rate'] = round(
                item['avg_defect_rate'] if item['avg_defect_rate'] else 0, 2
            )
        return wrap_response(data)

    @action(detail=False, methods=['get'], url_path='statistics/by-product')
    def statistics_by_product(self, request):
        """报工统计 - 按产品聚合"""
        queryset = self._get_filtered_queryset(request)
        queryset = queryset.values('product_code', 'product_name').annotate(
            total_orders=Count('id'),
            total_plan_qty=Coalesce(Sum('plan_qty'), 0),
            total_actual_qty=Coalesce(Sum('actual_qty'), 0),
            total_defect_qty=Coalesce(Sum('defect_qty'), 0),
            avg_completion_rate=Case(
                When(total_plan_qty__isnull=True, then=Value(0.0)),
                default=F('total_actual_qty') * 100.0 / F('total_plan_qty'),
                output_field=FloatField(),
            ),
        ).order_by('-total_actual_qty')

        data = list(queryset)
        for item in data:
            item['avg_completion_rate'] = round(
                item['avg_completion_rate'] if item['avg_completion_rate'] else 0, 2
            )
        return wrap_response(data)

    @action(detail=False, methods=['get'], url_path='export')
    def export_data(self, request):
        """导出报工数据为Excel"""
        queryset = self._get_filtered_queryset(request)
        data = queryset.values(
            'order_no', 'product_code', 'product_name', 'process_name',
            'workshop', 'line_code', 'plan_qty', 'actual_qty', 'defect_qty',
            'operator_name', 'report_date', 'duration', 'remark',
        )

        headers = [
            ('order_no', '工单号'),
            ('product_code', '产品编码'),
            ('product_name', '产品名称'),
            ('process_name', '工序名称'),
            ('workshop', '车间'),
            ('line_code', '产线编码'),
            ('plan_qty', '计划数量'),
            ('actual_qty', '实际数量'),
            ('defect_qty', '不良数量'),
            ('operator_name', '操作员'),
            ('report_date', '报工日期'),
            ('duration', '工时(分钟)'),
            ('remark', '备注'),
        ]

        # 转换为列表字典
        rows = []
        for item in data:
            row = {}
            for field, _ in headers:
                val = item.get(field, '')
                if hasattr(val, 'isoformat'):
                    val = str(val)
                row[field] = val
            rows.append(row)

        return export_to_excel(rows, headers, filename='报工数据.xlsx')
