"""
同步管理模块 - 视图
"""

import time
import logging

from django.conf import settings
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.generics import ListAPIView

from utils.pagination import StandardResultsSetPagination
from utils.sap_client import get_sap_client
from utils.sync_utils import calc_report_work_sync_range

from .models import SyncLog
from .serializers import (
    SyncLogSerializer,
    SyncTriggerSerializer,
    SyncConfigSerializer,
    SyncStatusSerializer,
)

logger = logging.getLogger(__name__)

TASK_MAP = {
    'sync_report_work': '报工数据同步',
    'sync_equipment': '设备数据同步',
    'sync_inventory': '库存数据同步',
}


def wrap_response(data, code=200, message='success'):
    return Response({'code': code, 'message': message, 'data': data})


def _do_sync(task_name, fetch_method, date_from=None, date_to=None, save_func=None, **kwargs):
    """
    执行同步的通用逻辑

    Args:
        task_name: 任务名称 (sync_report_work / sync_equipment / sync_inventory)
        fetch_method: SAP客户端的获取方法名 (fetch_report_work / fetch_equipment / fetch_inventory)
        date_from: 起始日期
        date_to: 结束日期
        save_func: 数据保存函数，接收 (sap_data_list) 返回 (success_count, fail_count)
        **kwargs: 其他参数，传递给 fetcher

    Returns:
        (SyncLog, duration_seconds)
    """
    # 记录开始
    sync_log = SyncLog.objects.create(
        task_name=task_name,
        status='start',
        date_from=date_from,
        date_to=date_to,
    )

    start_time = time.time()

    try:
        # 获取SAP客户端并拉取数据
        client = get_sap_client()
        client.connect()

        fetcher = getattr(client, fetch_method)
        if task_name == 'sync_inventory':
            sap_data = fetcher()
        else:
            sap_data = fetcher(date_from=date_from, date_to=date_to, **kwargs)

        client.disconnect()

        total = len(sap_data)

        # 保存数据
        if save_func and sap_data:
            success_count, fail_count = save_func(sap_data)
        else:
            success_count, fail_count = total, 0

        duration = int(time.time() - start_time)

        sync_log.status = 'success'
        sync_log.total_count = total
        sync_log.success_count = success_count
        sync_log.fail_count = fail_count
        sync_log.duration = duration
        sync_log.save()

        logger.info(f'[{task_name}] 同步成功: {total}条, 成功{success_count}, 失败{fail_count}, 耗时{duration}秒')
        return sync_log, duration

    except Exception as e:
        duration = int(time.time() - start_time)
        error_msg = str(e)

        sync_log.status = 'fail'
        sync_log.duration = duration
        sync_log.error_msg = error_msg
        sync_log.save()

        logger.error(f'[{task_name}] 同步失败: {error_msg}, 耗时{duration}秒')
        return sync_log, duration


def _save_report_work(sap_data):
    """保存报工数据到本地"""
    from apps.report_work.models import ReportWork

    success_count = 0
    fail_count = 0

    for item in sap_data:
        try:
            ReportWork.objects.update_or_create(
                order_no=item['AUFNR'],
                process_code=item['VORNR'],
                report_date=item['BUDAT'],
                defaults={
                    'product_code': item.get('MATNR', ''),
                    'product_name': item.get('MAKTX', ''),
                    'process_name': item.get('LTXA1', ''),
                    'workshop': item.get('WERKS', ''),
                    'line_code': item.get('ARBPL') or None,
                    'plan_qty': int(item.get('GAMNG', 0) or 0),
                    'actual_qty': int(item.get('LMNGA', 0) or 0),
                    'defect_qty': int(item.get('XMNGA', 0) or 0),
                    'operator_id': item.get('PERNR') or None,
                    'operator_name': item.get('SNAME') or None,
                    'start_time': item.get('START_TIME'),
                    'end_time': None,
                    'duration': None,
                    'sap_sync_time': timezone.now(),
                }
            )
            success_count += 1
        except Exception as e:
            logger.error(f'保存报工数据失败: {e}, 数据: {item}')
            fail_count += 1

    return success_count, fail_count


def _save_equipment(sap_data):
    """保存设备数据到本地"""
    from apps.equipment.models import Equipment

    success_count = 0
    fail_count = 0

    for item in sap_data:
        try:
            Equipment.objects.update_or_create(
                device_code=item['EQUNR'],
                record_date=item['BUDAT'],
                defaults={
                    'device_name': item['EQKTX'],
                    'device_type': item['EQART'],
                    'workshop': item['WERKS'],
                    'line_code': item.get('ARBPL'),
                    'status': item['STATUS'],
                    'run_duration': item.get('RUN_DURATION', 0),
                    'idle_duration': item.get('IDLE_DURATION', 0),
                    'fault_duration': item.get('FAULT_DURATION', 0),
                    'oee': item.get('OEE'),
                    'sap_sync_time': timezone.now(),
                }
            )
            success_count += 1
        except Exception as e:
            logger.error(f'保存设备数据失败: {e}, 数据: {item}')
            fail_count += 1

    return success_count, fail_count


def _save_inventory(sap_data):
    """保存库存数据到本地"""
    from apps.inventory.models import Inventory

    success_count = 0
    fail_count = 0

    for item in sap_data:
        try:
            Inventory.objects.update_or_create(
                material_code=item['MATNR'],
                warehouse=item['LGORT'],
                record_date=item['BUDAT'],
                defaults={
                    'material_name': item['MAKTX'],
                    'material_type': item['MTART'],
                    'location': item.get('LGPLA'),
                    'quantity': item['MENGE'],
                    'unit': item['MEINS'],
                    'min_stock': item.get('MIN_STOCK'),
                    'max_stock': item.get('MAX_STOCK'),
                    'alert_status': item.get('ALERT_STATUS', 'normal'),
                    'sap_sync_time': timezone.now(),
                }
            )
            success_count += 1
        except Exception as e:
            logger.error(f'保存库存数据失败: {e}, 数据: {item}')
            fail_count += 1

    return success_count, fail_count


@api_view(['POST'])
def sync_report_work(request):
    """
    手动触发报工数据同步

    支持两种模式：
    1. 不传参数 → 增量同步（自动计算日期范围，只获取新数据）
    2. 传 date_from/date_to → 按指定范围同步
    """
    serializer = SyncTriggerSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    date_from = serializer.validated_data.get('date_from')
    date_to = serializer.validated_data.get('date_to')
    latest_erzet = None

    # 未指定日期范围时，使用增量同步逻辑
    if not date_from and not date_to:
        date_from, date_to, latest_erzet = calc_report_work_sync_range()
        logger.info(f'增量同步: {date_from} ~ {date_to}, 最新时间: {latest_erzet}')

    sync_log, duration = _do_sync(
        task_name='sync_report_work',
        fetch_method='fetch_report_work',
        date_from=date_from,
        date_to=date_to,
        save_func=_save_report_work,
        latest_erzet=latest_erzet,
    )

    return wrap_response(SyncLogSerializer(sync_log).data, message='同步完成')


@api_view(['POST'])
def sync_equipment(request):
    """手动触发设备数据同步"""
    serializer = SyncTriggerSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    date_from = serializer.validated_data.get('date_from')
    date_to = serializer.validated_data.get('date_to')

    sync_log, duration = _do_sync(
        task_name='sync_equipment',
        fetch_method='fetch_equipment',
        date_from=date_from,
        date_to=date_to,
        save_func=_save_equipment,
    )

    return wrap_response(SyncLogSerializer(sync_log).data, message='同步完成')


@api_view(['POST'])
def sync_inventory(request):
    """手动触发库存数据同步"""
    sync_log, duration = _do_sync(
        task_name='sync_inventory',
        fetch_method='fetch_inventory',
        save_func=_save_inventory,
    )

    return wrap_response(SyncLogSerializer(sync_log).data, message='同步完成')


@api_view(['GET'])
def sync_status(request):
    """查询各模块同步状态"""
    results = []
    for task_name, display_name in TASK_MAP.items():
        last_log = SyncLog.objects.filter(task_name=task_name).first()
        results.append({
            'task_name': task_name,
            'task_display': display_name,
            'last_run': last_log.created_at if last_log else None,
            'last_status': last_log.status if last_log else None,
            'last_duration': last_log.duration if last_log else None,
            'last_count': last_log.total_count if last_log else None,
        })

    serializer = SyncStatusSerializer(results, many=True)
    return wrap_response(serializer.data)


class SyncLogListView(ListAPIView):
    """同步日志列表"""
    queryset = SyncLog.objects.all()
    serializer_class = SyncLogSerializer
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        qs = super().get_queryset()
        task_name = self.request.query_params.get('task_name')
        log_status = self.request.query_params.get('status')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if task_name:
            qs = qs.filter(task_name=task_name)
        if log_status:
            qs = qs.filter(status=log_status)
        if start_date:
            qs = qs.filter(created_at__date__gte=start_date)
        if end_date:
            qs = qs.filter(created_at__date__lte=end_date)

        return qs


@api_view(['GET', 'PUT'])
def sync_config(request):
    """获取/更新同步配置"""
    from apps.users.models import SystemConfig

    if request.method == 'GET':
        config_data = {
            'report_work_interval': int(SystemConfig.get_value('sync_report_work_interval', '60')),
            'equipment_interval': int(SystemConfig.get_value('sync_equipment_interval', '60')),
            'inventory_interval': int(SystemConfig.get_value('sync_inventory_interval', '300')),
            'client_type': getattr(settings, 'SAP_CLIENT_TYPE', 'mock'),
        }
        return wrap_response(config_data)

    # PUT
    serializer = SyncConfigSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    # 从SAP客户端类型获取
    client_type = data.get('client_type', 'mock')
    client = get_sap_client()
    test_result = client.test_connection()

    result = {
        'report_work_interval': data['report_work_interval'],
        'equipment_interval': data['equipment_interval'],
        'inventory_interval': data['inventory_interval'],
        'client_type': client_type,
        'connection_test': test_result,
    }

    return wrap_response(result, message='配置更新成功')
