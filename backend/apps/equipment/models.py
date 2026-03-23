"""
设备模块 - 模型定义
"""

from django.db import models


class Equipment(models.Model):
    """
    设备数据表 (prod_equipment)
    """

    STATUS_CHOICES = (
        ('running', '运行中'),
        ('idle', '待机'),
        ('fault', '故障'),
        ('maintain', '维护'),
    )

    device_code = models.CharField('设备编码', max_length=50)
    device_name = models.CharField('设备名称', max_length=100)
    device_type = models.CharField('设备类型', max_length=50)
    workshop = models.CharField('所属车间', max_length=50)
    line_code = models.CharField('所属产线', max_length=50, blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='idle')
    run_duration = models.IntegerField('运行时长(分钟)', default=0)
    idle_duration = models.IntegerField('待机时长(分钟)', default=0)
    fault_duration = models.IntegerField('故障时长(分钟)', default=0)
    oee = models.DecimalField('OEE值', max_digits=5, decimal_places=2, blank=True, null=True)
    record_date = models.DateField('记录日期')
    record_time = models.DateTimeField('记录时间', auto_now_add=True)
    sap_sync_time = models.DateTimeField('SAP同步时间', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'prod_equipment'
        verbose_name = '设备数据'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['device_code'], name='idx_device_code'),
            models.Index(fields=['record_date'], name='idx_record_date'),
            models.Index(fields=['workshop', 'status'], name='idx_workshop_status'),
        ]

    def __str__(self):
        return f'{self.device_code} - {self.device_name}'

    @property
    def total_duration(self):
        """总时长"""
        return self.run_duration + self.idle_duration + self.fault_duration
