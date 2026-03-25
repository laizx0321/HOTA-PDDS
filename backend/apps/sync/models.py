"""
同步管理模块 - 模型定义
"""

from django.db import models


class SyncLog(models.Model):
    """
    同步日志表 (sys_sync_log)

    记录每次数据同步的执行结果。
    """
    TASK_CHOICES = [
        ('sync_report_work', '报工数据同步'),
        ('sync_equipment', '设备数据同步'),
        ('sync_inventory', '库存数据同步'),
    ]
    STATUS_CHOICES = [
        ('start', '开始'),
        ('success', '成功'),
        ('fail', '失败'),
    ]

    task_name = models.CharField('任务名称', max_length=50, choices=TASK_CHOICES)
    status = models.CharField('执行状态', max_length=20, choices=STATUS_CHOICES, default='start')
    total_count = models.IntegerField('总数据量', default=0)
    success_count = models.IntegerField('成功数量', default=0)
    fail_count = models.IntegerField('失败数量', default=0)
    duration = models.IntegerField('耗时(秒)', default=0)
    error_msg = models.TextField('错误信息', blank=True, null=True)
    date_from = models.DateField('数据起始日期', blank=True, null=True)
    date_to = models.DateField('数据结束日期', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_sync_log'
        verbose_name = '同步日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['task_name'], name='idx_sync_task_name'),
            models.Index(fields=['status'], name='idx_sync_status'),
            models.Index(fields=['created_at'], name='idx_sync_created_at'),
        ]

    def __str__(self):
        return f'{self.get_task_name_display()} - {self.get_status_display()} ({self.created_at:%Y-%m-%d %H:%M})'
