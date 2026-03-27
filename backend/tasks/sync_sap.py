"""
SAP数据同步任务

通过 Celery Beat 定时触发，调用 SAP 客户端获取数据并写入本地数据库。
"""

import time
import logging

from celery import shared_task
from django.utils import timezone

from utils.sync_utils import calc_report_work_sync_range

logger = logging.getLogger(__name__)


def _do_sync_task(task_name, fetch_method, save_func, date_from=None, date_to=None, **kwargs):
    """
    通用同步任务逻辑

    Args:
        task_name: 任务名称 (用于日志)
        fetch_method: SAP客户端方法名
        save_func: 数据保存函数
        date_from/date_to: 数据日期范围 (可选)
        **kwargs: 其他参数，传递给 fetcher
    """
    from utils.sap_client import get_sap_client
    from apps.sync.models import SyncLog

    # 创建同步日志
    sync_log = SyncLog.objects.create(
        task_name=task_name,
        status='start',
        date_from=date_from,
        date_to=date_to,
    )

    start_time = time.time()

    try:
        # 获取SAP客户端
        client = get_sap_client()
        client.connect()

        # 拉取数据
        fetcher = getattr(client, fetch_method)
        if task_name == 'sync_inventory':
            sap_data = fetcher()
        else:
            sap_data = fetcher(date_from=date_from, date_to=date_to, **kwargs)

        client.disconnect()

        total = len(sap_data)

        # 保存数据
        if sap_data:
            success_count, fail_count = save_func(sap_data)
        else:
            success_count, fail_count = 0, 0

        duration = int(time.time() - start_time)

        sync_log.status = 'success'
        sync_log.total_count = total
        sync_log.success_count = success_count
        sync_log.fail_count = fail_count
        sync_log.duration = duration
        sync_log.save()

        logger.info(f'[{task_name}] 同步成功: {total}条, 成功{success_count}, 失败{fail_count}, 耗时{duration}秒')
        return {'status': 'success', 'total': total, 'success': success_count, 'fail': fail_count, 'duration': duration}

    except Exception as e:
        duration = int(time.time() - start_time)
        error_msg = str(e)

        sync_log.status = 'fail'
        sync_log.duration = duration
        sync_log.error_msg = error_msg
        sync_log.save()

        logger.error(f'[{task_name}] 同步失败: {error_msg}, 耗时{duration}秒')
        raise


def _save_report_work(sap_data):
    """保存报工数据"""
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
            logger.error(f'保存报工数据失败: {e}')
            fail_count += 1

    return success_count, fail_count


def _save_equipment(sap_data):
    """保存设备数据"""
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
            logger.error(f'保存设备数据失败: {e}')
            fail_count += 1

    return success_count, fail_count


def _save_inventory(sap_data):
    """保存库存数据"""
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
            logger.error(f'保存库存数据失败: {e}')
            fail_count += 1

    return success_count, fail_count


@shared_task(bind=True, max_retries=3)
def sync_report_work(self):
    """
    同步报工数据 - 每3分钟执行（增量同步）

    自动计算日期范围：
    - 有历史数据 → 从最新日期开始，只获取比最新时间更新的数据
    - 无历史数据 → 从 2026-03-20 开始
    """
    try:
        date_from, date_to, latest_erzet = calc_report_work_sync_range()
        logger.info(f'增量同步: {date_from} ~ {date_to}, 最新时间: {latest_erzet}')

        return _do_sync_task(
            task_name='sync_report_work',
            fetch_method='fetch_report_work',
            save_func=_save_report_work,
            date_from=date_from,
            date_to=date_to,
            latest_erzet=latest_erzet,
        )
    except Exception as e:
        logger.error(f'报工数据同步任务异常: {e}')
        self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3)
def sync_equipment(self):
    """同步设备数据 - 每分钟执行"""
    try:
        return _do_sync_task(
            task_name='sync_equipment',
            fetch_method='fetch_equipment',
            save_func=_save_equipment,
        )
    except Exception as e:
        logger.error(f'设备数据同步任务异常: {e}')
        self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3)
def sync_inventory(self):
    """同步库存数据 - 每5分钟执行"""
    try:
        return _do_sync_task(
            task_name='sync_inventory',
            fetch_method='fetch_inventory',
            save_func=_save_inventory,
        )
    except Exception as e:
        logger.error(f'库存数据同步任务异常: {e}')
        self.retry(exc=e, countdown=60)
