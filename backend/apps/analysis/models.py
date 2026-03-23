"""
数据分析模块 - 模型定义
"""

from django.db import models


class DailySummary(models.Model):
    """
    每日汇总表 (prod_daily_summary)
    """
    summary_date = models.DateField('汇总日期')
    workshop = models.CharField('车间', max_length=50)
    line_code = models.CharField('产线', max_length=50, blank=True, null=True)
    total_plan_qty = models.IntegerField('总计划量', default=0)
    total_actual_qty = models.IntegerField('总实际量', default=0)
    total_defect_qty = models.IntegerField('总不良量', default=0)
    completion_rate = models.DecimalField('完成率', max_digits=5, decimal_places=2, blank=True, null=True)
    defect_rate = models.DecimalField('不良率', max_digits=5, decimal_places=2, blank=True, null=True)
    avg_oee = models.DecimalField('平均OEE', max_digits=5, decimal_places=2, blank=True, null=True)
    running_count = models.IntegerField('运行设备数', default=0)
    fault_count = models.IntegerField('故障设备数', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'prod_daily_summary'
        verbose_name = '每日汇总'
        verbose_name_plural = verbose_name
        unique_together = ['summary_date', 'workshop', 'line_code']
        indexes = [
            models.Index(fields=['summary_date'], name='idx_summary_date'),
        ]

    def __str__(self):
        return f'{self.summary_date} - {self.workshop}'
