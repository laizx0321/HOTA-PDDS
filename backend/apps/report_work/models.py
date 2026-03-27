"""
报工模块 - 模型定义
"""

from django.db import models


class ReportWork(models.Model):
    """
    报工数据表 (prod_report_work)
    """
    order_no = models.CharField('工单号', max_length=50)
    product_code = models.CharField('产品编码', max_length=50)
    product_name = models.CharField('产品名称', max_length=100)
    process_code = models.CharField('工序编码', max_length=50)
    process_name = models.CharField('工序名称', max_length=100)
    workshop = models.CharField('车间', max_length=50)
    line_code = models.CharField('产线编码', max_length=50, blank=True, null=True)
    plan_qty = models.IntegerField('计划数量', default=0)
    actual_qty = models.IntegerField('实际数量', default=0)
    defect_qty = models.IntegerField('不良数量', default=0)
    operator_id = models.CharField('操作员ID', max_length=50, blank=True, null=True)
    operator_name = models.CharField('操作员姓名', max_length=50, blank=True, null=True)
    report_date = models.DateField('报工日期')
    start_time = models.DateTimeField('开始时间', blank=True, null=True)
    end_time = models.DateTimeField('结束时间', blank=True, null=True)
    duration = models.IntegerField('工时(分钟)', blank=True, null=True)
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    sap_sync_time = models.DateTimeField('SAP同步时间', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'prod_report_work'
        verbose_name = '报工数据'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['order_no'], name='idx_order_no'),
            models.Index(fields=['report_date'], name='idx_report_date'),
            models.Index(fields=['workshop', 'line_code'], name='idx_workshop_line'),
            models.Index(fields=['product_code'], name='idx_product_code'),
        ]

    def __str__(self):
        return f'{self.order_no} - {self.product_name}'

    @property
    def completion_rate(self):
        """完成率"""
        if self.plan_qty == 0:
            return 0
        return round(self.actual_qty / self.plan_qty * 100, 2)

    @property
    def defect_rate(self):
        """不良率"""
        if self.actual_qty == 0:
            return 0
        return round(self.defect_qty / self.actual_qty * 100, 2)
