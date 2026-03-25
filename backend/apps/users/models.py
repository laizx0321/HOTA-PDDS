"""
用户权限模块 - 模型定义
"""

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


class Role(models.Model):
    """
    角色表 (sys_role)
    """
    name = models.CharField('角色名称', max_length=50)
    code = models.CharField('角色编码', max_length=50, unique=True)
    description = models.CharField('角色描述', max_length=200, blank=True, null=True)
    permissions = models.JSONField('权限列表', default=list)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'sys_role'
        verbose_name = '角色'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    """
    自定义用户管理器
    """
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('用户名不能为空')
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(username, password, **extra_fields)


class User(AbstractBaseUser):
    """
    用户表 (sys_user)
    """
    username = models.CharField('用户名', max_length=50, unique=True)
    password = models.CharField('密码', max_length=128)
    real_name = models.CharField('真实姓名', max_length=50)
    email = models.EmailField('邮箱', max_length=100, blank=True, null=True)
    phone = models.CharField('手机号', max_length=20, blank=True, null=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, verbose_name='角色', related_name='users')
    workshop = models.CharField('所属车间', max_length=50, blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    is_staff = models.BooleanField('是否员工', default=False)
    is_superuser = models.BooleanField('是否超级管理员', default=False)
    last_login = models.DateTimeField('最后登录时间', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['real_name', 'role_id']

    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username

    def has_perm(self, perm, obj=None):
        if self.is_superuser:
            return True
        return perm in (self.role.permissions or [])

    def has_module_perms(self, app_label):
        return True

    @property
    def permissions_list(self):
        """获取用户权限列表"""
        if self.is_superuser:
            return ['all']
        return self.role.permissions or []


class OperationLog(models.Model):
    """
    操作日志表 (sys_log)
    """
    user_id = models.BigIntegerField('操作用户ID')
    username = models.CharField('操作用户名', max_length=50)
    action = models.CharField('操作类型', max_length=50)
    module = models.CharField('操作模块', max_length=50)
    detail = models.TextField('操作详情', blank=True, null=True)
    ip = models.CharField('操作IP', max_length=50)
    user_agent = models.CharField('浏览器信息', max_length=500, blank=True, null=True)
    status = models.BooleanField('状态', default=True)
    created_at = models.DateTimeField('操作时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_log'
        verbose_name = '操作日志'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['user_id'], name='idx_user_id'),
            models.Index(fields=['created_at'], name='idx_log_created_at'),
        ]

    def __str__(self):
        return f'{self.username} - {self.action}'


class SystemConfig(models.Model):
    """
    系统配置表 (sys_config)
    """
    config_key = models.CharField('配置键', max_length=100, unique=True)
    config_value = models.TextField('配置值')
    description = models.CharField('配置说明', max_length=200, blank=True, null=True)
    updated_by = models.BigIntegerField('更新人', blank=True, null=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'sys_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.config_key

    @classmethod
    def get_value(cls, key, default=None):
        """获取配置值"""
        try:
            return cls.objects.get(config_key=key).config_value
        except cls.DoesNotExist:
            return default

    @classmethod
    def set_value(cls, key, value, description=None, updated_by=None):
        """设置配置值"""
        obj, created = cls.objects.update_or_create(
            config_key=key,
            defaults={
                'config_value': str(value),
                'description': description,
                'updated_by': updated_by,
            }
        )
        return obj


class ScheduledTask(models.Model):
    """
    定时任务表 (sys_task)
    """
    name = models.CharField('任务名称', max_length=100)
    task_name = models.CharField('Celery任务名', max_length=200)
    schedule = models.CharField('调度规则', max_length=100)
    is_active = models.BooleanField('是否启用', default=True)
    last_run_at = models.DateTimeField('上次执行时间', blank=True, null=True)
    next_run_at = models.DateTimeField('下次执行时间', blank=True, null=True)
    last_status = models.CharField('上次执行状态', max_length=20, blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_task'
        verbose_name = '定时任务'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name
