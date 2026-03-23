"""
库存模块 - 模型定义
"""

from django.db import models


class Inventory(models.Model):
    """
    库存数据表 (prod_inventory)
    """

    ALERT_STATUS_CHOICES = (
        ('normal', '正常'),
        ('low', '低库存'),
        ('high', '超储'),
    )

    material_code = models.CharField('物料编码', max_length=50)
    material_name = models.CharField('物料名称', max_length=100)
    material_type = models.CharField('物料类型', max_length=50)
    warehouse = models.CharField('仓库', max_length=50)
    location = models.CharField('库位', max_length=50, blank=True, null=True)
    quantity = models.DecimalField('库存数量', max_digits=12, decimal_places=2, default=0)
    unit = models.CharField('单位', max_length=20)
    min_stock = models.DecimalField('最低库存', max_digits=12, decimal_places=2, blank=True, null=True)
    max_stock = models.DecimalField('最高库存', max_digits=12, decimal_places=2, blank=True, null=True)
    alert_status = models.CharField('预警状态', max_length=20, choices=ALERT_STATUS_CHOICES, default='normal')
    record_date = models.DateField('记录日期')
    sap_sync_time = models.DateTimeField('SAP同步时间', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'prod_inventory'
        verbose_name = '库存数据'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['material_code'], name='idx_inv_material_code'),
            models.Index(fields=['warehouse'], name='idx_inv_warehouse'),
            models.Index(fields=['record_date'], name='idx_inv_record_date'),
            models.Index(fields=['alert_status'], name='idx_inv_alert_status'),
        ]

    def __str__(self):
        return f'{self.material_code} - {self.material_name}'
