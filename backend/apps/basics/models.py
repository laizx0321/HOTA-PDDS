"""
基础数据模块 - 模型定义
"""

from django.db import models


class Workshop(models.Model):
    """
    车间表 (basics_workshop)
    """
    code = models.CharField('车间编码', max_length=32, unique=True)
    name = models.CharField('车间名称', max_length=64)
    description = models.CharField('描述', max_length=255, blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'basics_workshop'
        verbose_name = '车间'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class ProductionLine(models.Model):
    """
    产线表 (basics_production_line)
    """
    code = models.CharField('产线编码', max_length=32, unique=True)
    name = models.CharField('产线名称', max_length=64)
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE, verbose_name='所属车间', related_name='production_lines')
    description = models.CharField('描述', max_length=255, blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'basics_production_line'
        verbose_name = '产线'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['workshop'], name='idx_workshop_id'),
        ]

    def __str__(self):
        return self.name


class Team(models.Model):
    """
    班组表 (basics_team)
    """
    code = models.CharField('班组编码', max_length=32, unique=True)
    name = models.CharField('班组名称', max_length=64)
    line = models.ForeignKey(ProductionLine, on_delete=models.CASCADE, verbose_name='所属产线', related_name='teams')
    leader_id = models.BigIntegerField('班组长用户ID', blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'basics_team'
        verbose_name = '班组'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['line'], name='idx_line_id'),
        ]

    def __str__(self):
        return self.name


class Device(models.Model):
    """
    设备基础信息表 (basics_device)
    """
    code = models.CharField('设备编码', max_length=32, unique=True)
    name = models.CharField('设备名称', max_length=64)
    device_type = models.CharField('设备类型', max_length=50)
    line = models.ForeignKey(ProductionLine, on_delete=models.CASCADE, verbose_name='所属产线', related_name='devices')
    spec = models.CharField('设备规格', max_length=255, blank=True, null=True)
    last_maintain_time = models.DateTimeField('上次保养时间', blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'basics_device'
        verbose_name = '设备'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['line'], name='idx_device_line_id'),
        ]

    def __str__(self):
        return f'{self.code} - {self.name}'


class Material(models.Model):
    """
    物料表 (basics_material)
    """
    code = models.CharField('物料编码', max_length=32, unique=True)
    name = models.CharField('物料名称', max_length=64)
    material_type = models.CharField('物料类型', max_length=50)
    spec = models.CharField('规格型号', max_length=255, blank=True, null=True)
    unit = models.CharField('单位', max_length=16)
    safety_stock = models.DecimalField('安全库存', max_digits=12, decimal_places=3, blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'basics_material'
        verbose_name = '物料'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['material_type'], name='idx_material_type'),
        ]

    def __str__(self):
        return f'{self.code} - {self.name}'


class Warehouse(models.Model):
    """
    仓库表 (basics_warehouse)
    """
    code = models.CharField('仓库编码', max_length=32, unique=True)
    name = models.CharField('仓库名称', max_length=64)
    description = models.CharField('描述', max_length=255, blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'basics_warehouse'
        verbose_name = '仓库'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name
