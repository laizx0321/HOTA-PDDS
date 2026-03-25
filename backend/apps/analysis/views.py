"""
数据分析模块 - 视图

提供产量分析、效率分析、异常分析、对比分析接口
"""

from datetime import timedelta
from django.db.models import Sum, Count, Avg, F, Q, Case, When, FloatField, Value
from django.db.models.functions import Coalesce, TruncDate, TruncWeek, TruncMonth
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.report_work.models import ReportWork


def wrap_response(data, code=200, message='success'):
    """统一响应格式"""
    return Response({
        'code': code,
        'message': message,
        'data': data,
    })


def get_filtered_queryset(request):
    """获取过滤后的查询集"""
    queryset = ReportWork.objects.all()
    
    date_from = request.query_params.get('date_from')
    date_to = request.query_params.get('date_to')
    workshop = request.query_params.get('workshop')
    line_code = request.query_params.get('line_code')
    
    if date_from:
        queryset = queryset.filter(report_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(report_date__lte=date_to)
    if workshop:
        queryset = queryset.filter(workshop=workshop)
    if line_code:
        queryset = queryset.filter(line_code=line_code)
    
    return queryset


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def output_analysis(request):
    """
    产量分析
    
    GET /api/v1/analysis/output/
    Query Params:
        - date_from: 开始日期 (YYYY-MM-DD)
        - date_to: 结束日期 (YYYY-MM-DD)
        - group_by: 时间粒度 (day/week/month)
        - workshop: 车间筛选
        - line_code: 产线筛选
    
    Returns:
        {
            "code": 200,
            "message": "success",
            "data": {
                "trend": [{"date": "2026-03-23", "plan_qty": 1000, "actual_qty": 950, "defect_qty": 10}, ...],
                "by_line": [{"line_code": "产线A", "total_qty": 3200}, ...],
                "summary": {"total_plan": 10000, "total_actual": 9500, "total_defect": 100, "completion_rate": 95.0}
            }
        }
    """
    queryset = get_filtered_queryset(request)
    group_by = request.query_params.get('group_by', 'day')
    
    # 时间趋势数据
    if group_by == 'week':
        trend_qs = queryset.annotate(date=TruncWeek('report_date'))
    elif group_by == 'month':
        trend_qs = queryset.annotate(date=TruncMonth('report_date'))
    else:
        trend_qs = queryset.annotate(date=TruncDate('report_date'))
    
    trend_data = trend_qs.values('date').annotate(
        plan_qty=Coalesce(Sum('plan_qty'), 0),
        actual_qty=Coalesce(Sum('actual_qty'), 0),
        defect_qty=Coalesce(Sum('defect_qty'), 0),
    ).order_by('date')
    
    # 转换日期格式
    trend_list = []
    for item in trend_data:
        trend_list.append({
            'date': item['date'].strftime('%Y-%m-%d') if hasattr(item['date'], 'strftime') else str(item['date']),
            'plan_qty': item['plan_qty'],
            'actual_qty': item['actual_qty'],
            'defect_qty': item['defect_qty'],
        })
    
    # 按产线分布
    by_line_data = queryset.values('line_code').annotate(
        total_qty=Coalesce(Sum('actual_qty'), 0),
    ).order_by('-total_qty')
    
    by_line_list = []
    for item in by_line_data:
        by_line_list.append({
            'line_code': item['line_code'] or '未知',
            'total_qty': item['total_qty'],
        })
    
    # 汇总数据
    summary_qs = queryset.aggregate(
        total_plan=Coalesce(Sum('plan_qty'), 0),
        total_actual=Coalesce(Sum('actual_qty'), 0),
        total_defect=Coalesce(Sum('defect_qty'), 0),
    )
    
    completion_rate = 0
    if summary_qs['total_plan'] > 0:
        completion_rate = round(summary_qs['total_actual'] / summary_qs['total_plan'] * 100, 2)
    
    return wrap_response({
        'trend': trend_list,
        'by_line': by_line_list,
        'summary': {
            'total_plan': summary_qs['total_plan'],
            'total_actual': summary_qs['total_actual'],
            'total_defect': summary_qs['total_defect'],
            'completion_rate': completion_rate,
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def efficiency_analysis(request):
    """
    效率分析
    
    GET /api/v1/analysis/efficiency/
    Query Params:
        - date_from: 开始日期
        - date_to: 结束日期
        - workshop: 车间筛选
    
    Returns:
        {
            "code": 200,
            "message": "success",
            "data": {
                "oee": 87.3,
                "trend": [{"date": "2026-03-23", "oee": 85, "completion_rate": 95, "defect_rate": 1.5}, ...]
            }
        }
    """
    queryset = get_filtered_queryset(request)
    
    # OEE计算 (简化版：OEE = 完成率 * (1 - 不良率))
    summary = queryset.aggregate(
        total_plan=Coalesce(Sum('plan_qty'), 0),
        total_actual=Coalesce(Sum('actual_qty'), 0),
        total_defect=Coalesce(Sum('defect_qty'), 0),
    )
    
    completion_rate = 0
    quality_rate = 100
    
    if summary['total_plan'] > 0:
        completion_rate = round(summary['total_actual'] / summary['total_plan'] * 100, 2)
    if summary['total_actual'] > 0:
        quality_rate = round((summary['total_actual'] - summary['total_defect']) / summary['total_actual'] * 100, 2)
    
    oee = round(completion_rate * quality_rate / 100, 2)
    
    # 效率趋势数据
    trend_data = queryset.values('report_date').annotate(
        plan_qty=Coalesce(Sum('plan_qty'), 0),
        actual_qty=Coalesce(Sum('actual_qty'), 0),
        defect_qty=Coalesce(Sum('defect_qty'), 0),
    ).order_by('report_date')
    
    trend_list = []
    for item in trend_data:
        completion = round(item['actual_qty'] / item['plan_qty'] * 100, 2) if item['plan_qty'] > 0 else 0
        quality = round((item['actual_qty'] - item['defect_qty']) / item['actual_qty'] * 100, 2) if item['actual_qty'] > 0 else 100
        day_oee = round(completion * quality / 100, 2)
        
        trend_list.append({
            'date': item['report_date'].strftime('%Y-%m-%d') if hasattr(item['report_date'], 'strftime') else str(item['report_date']),
            'oee': day_oee,
            'completion_rate': completion,
            'quality_rate': quality,
        })
    
    return wrap_response({
        'oee': oee,
        'completion_rate': completion_rate,
        'quality_rate': quality_rate,
        'trend': trend_list,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def exception_analysis(request):
    """
    异常分析
    
    GET /api/v1/analysis/exception/
    Query Params:
        - date_from: 开始日期
        - date_to: 结束日期
        - workshop: 车间筛选
    
    Returns:
        {
            "code": 200,
            "message": "success",
            "data": {
                "distribution": [{"type": "高不良率", "count": 35, "rate": 3.5}, ...],
                "ranking": [{"name": "产品A", "defect_qty": 100, "defect_rate": 5.2}, ...]
            }
        }
    """
    queryset = get_filtered_queryset(request)
    
    # 按不良率区间统计异常分布
    # 高不良率 (>5%), 中不良率 (2%-5%), 低不良率 (<2%), 正常 (0)
    high_defect = queryset.filter(
        actual_qty__gt=0,
        defect_qty__gt=0
    ).extra(
        where=['defect_qty * 100.0 / actual_qty > 5']
    ).count()
    
    medium_defect = queryset.filter(
        actual_qty__gt=0,
        defect_qty__gt=0
    ).extra(
        where=['defect_qty * 100.0 / actual_qty BETWEEN 2 AND 5']
    ).count()
    
    low_defect = queryset.filter(
        actual_qty__gt=0,
        defect_qty__gt=0
    ).extra(
        where=['defect_qty * 100.0 / actual_qty > 0 AND defect_qty * 100.0 / actual_qty < 2']
    ).count()
    
    normal = queryset.filter(
        Q(defect_qty=0) | Q(actual_qty=0)
    ).count()
    
    total_count = queryset.count()
    
    distribution = []
    if total_count > 0:
        distribution = [
            {'type': '高不良率(>5%)', 'count': high_defect, 'rate': round(high_defect / total_count * 100, 2)},
            {'type': '中不良率(2-5%)', 'count': medium_defect, 'rate': round(medium_defect / total_count * 100, 2)},
            {'type': '低不良率(<2%)', 'count': low_defect, 'rate': round(low_defect / total_count * 100, 2)},
            {'type': '正常(0%)', 'count': normal, 'rate': round(normal / total_count * 100, 2)},
        ]
    
    # 异常排名 (按产品统计不良率)
    ranking_data = queryset.filter(defect_qty__gt=0).values('product_code', 'product_name').annotate(
        total_actual=Coalesce(Sum('actual_qty'), 0),
        total_defect=Coalesce(Sum('defect_qty'), 0),
    ).order_by('-total_defect')[:20]
    
    ranking_list = []
    for item in ranking_data:
        defect_rate = 0
        if item['total_actual'] > 0:
            defect_rate = round(item['total_defect'] / item['total_actual'] * 100, 2)
        
        ranking_list.append({
            'product_code': item['product_code'],
            'product_name': item['product_name'] or '未知',
            'total_actual': item['total_actual'],
            'total_defect': item['total_defect'],
            'defect_rate': defect_rate,
        })
    
    return wrap_response({
        'distribution': distribution,
        'ranking': ranking_list,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def compare_analysis(request):
    """
    对比分析
    
    GET /api/v1/analysis/compare/
    Query Params:
        - date_from: 开始日期
        - date_to: 结束日期
        - compare_by: 对比维度 (line/workshop)
    
    Returns:
        {
            "code": 200,
            "message": "success",
            "data": [
                {"name": "产线A", "total_qty": 3200, "oee": 87, "completion_rate": 96, "defect_rate": 2.0},
                ...
            ]
        }
    """
    queryset = get_filtered_queryset(request)
    compare_by = request.query_params.get('compare_by', 'line')
    
    if compare_by == 'workshop':
        group_field = 'workshop'
    else:
        group_field = 'line_code'
    
    compare_data = queryset.values(group_field).annotate(
        total_plan=Coalesce(Sum('plan_qty'), 0),
        total_actual=Coalesce(Sum('actual_qty'), 0),
        total_defect=Coalesce(Sum('defect_qty'), 0),
    ).order_by(group_field)
    
    result_list = []
    for item in compare_data:
        name = item[group_field] or '未知'
        
        completion_rate = 0
        if item['total_plan'] > 0:
            completion_rate = round(item['total_actual'] / item['total_plan'] * 100, 2)
        
        defect_rate = 0
        if item['total_actual'] > 0:
            defect_rate = round(item['total_defect'] / item['total_actual'] * 100, 2)
        
        quality_rate = round(100 - defect_rate, 2)
        oee = round(completion_rate * quality_rate / 100, 2)
        
        result_list.append({
            'name': name,
            'total_qty': item['total_actual'],
            'oee': oee,
            'completion_rate': completion_rate,
            'defect_rate': defect_rate,
        })
    
    return wrap_response(result_list)
