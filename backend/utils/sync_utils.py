"""
同步工具函数

提供增量同步所需的日期范围计算逻辑。
"""

from datetime import datetime

from django.utils import timezone

# 报工数据最早同步日期（SAP历史数据量大，限制起始日期）
REPORT_WORK_DATE_FROM_MIN = '2026-03-20'


def calc_report_work_sync_range():
    """
    计算报工数据增量同步的日期范围

    逻辑：
    1. 查询本地 prod_report_work 最大 report_date 和对应的 start_time
    2. 有数据 → date_from = 最新日期，同时返回最新 ERZET 用于过滤
    3. 无数据 → date_from = 2026-03-20（默认起始日期）
    4. date_to = 今天

    注意：SAP 的 ERZET 是北京时间，本地 start_time 存储的是 UTC 时间
    比较时需要将 start_time 转换为北京时间后再格式化为 ERZET

    Returns:
        tuple: (date_from, date_to, latest_erzet)
            - date_from: 起始日期 YYYY-MM-DD
            - date_to: 结束日期 YYYY-MM-DD
            - latest_erzet: 最新报工时间 HHMMSS（北京时间），用于过滤重复数据
    """
    from apps.report_work.models import ReportWork
    import pytz

    today = timezone.now().strftime('%Y-%m-%d')

    # 查询本地最新报工记录
    latest_record = ReportWork.objects.order_by('-report_date', '-start_time').first()

    if latest_record:
        # 有历史数据，从最新日期开始同步
        date_from = latest_record.report_date.strftime('%Y-%m-%d')

        # 将 UTC 时间转换为北京时间，再格式化为 ERZET
        if latest_record.start_time:
            # 转换为北京时间
            beijing_tz = pytz.timezone('Asia/Shanghai')
            beijing_time = latest_record.start_time.astimezone(beijing_tz)
            latest_erzet = beijing_time.strftime('%H%M%S')
        else:
            latest_erzet = '000000'
    else:
        # 无历史数据，使用默认起始日期
        date_from = REPORT_WORK_DATE_FROM_MIN
        latest_erzet = None

    return date_from, today, latest_erzet
