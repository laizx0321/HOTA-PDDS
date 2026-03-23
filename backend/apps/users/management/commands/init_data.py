"""
初始化数据管理命令
"""

from django.core.management.base import BaseCommand
from apps.users.models import Role, User, SystemConfig


class Command(BaseCommand):
    help = '初始化系统数据（角色、管理员账号、系统配置）'

    def handle(self, *args, **options):
        self.stdout.write('开始初始化系统数据...')

        # 创建默认角色
        self.create_roles()

        # 创建管理员账号
        self.create_admin()

        # 创建系统配置
        self.create_configs()

        self.stdout.write(self.style.SUCCESS('系统数据初始化完成！'))

    def create_roles(self):
        """创建默认角色"""
        roles_data = [
            {
                'name': '系统管理员',
                'code': 'admin',
                'description': '拥有所有权限',
                'permissions': ['all'],
            },
            {
                'name': '生产主管',
                'code': 'manager',
                'description': '生产数据查看和分析',
                'permissions': [
                    'report_work:read',
                    'report_work:export',
                    'equipment:read',
                    'inventory:read',
                    'analysis:read',
                    'export',
                ],
            },
            {
                'name': '普通用户',
                'code': 'viewer',
                'description': '基础数据查看',
                'permissions': [
                    'dashboard:read',
                    'analysis:read',
                ],
            },
        ]

        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                code=role_data['code'],
                defaults=role_data
            )
            if created:
                self.stdout.write(f'  创建角色: {role.name}')
            else:
                self.stdout.write(f'  角色已存在: {role.name}')

    def create_admin(self):
        """创建管理员账号"""
        admin_role = Role.objects.filter(code='admin').first()

        if not admin_role:
            self.stdout.write(self.style.ERROR('  错误: 找不到管理员角色'))
            return

        if User.objects.filter(username='admin').exists():
            self.stdout.write('  管理员账号已存在: admin')
            return

        user = User.objects.create_user(
            username='admin',
            password='admin123',
            real_name='系统管理员',
            role=admin_role,
            is_staff=True,
            is_superuser=True,
            status=True,
        )
        self.stdout.write(f'  创建管理员账号: {user.username} (密码: admin123)')

    def create_configs(self):
        """创建系统配置"""
        configs_data = [
            {
                'config_key': 'sync_interval',
                'config_value': '60',
                'description': '数据同步间隔（秒）',
            },
            {
                'config_key': 'data_retention_days',
                'config_value': '365',
                'description': '数据保留天数',
            },
            {
                'config_key': 'alert_enabled',
                'config_value': 'true',
                'description': '告警开关',
            },
            {
                'config_key': 'export_max_rows',
                'config_value': '10000',
                'description': '导出最大行数',
            },
        ]

        for config_data in configs_data:
            config, created = SystemConfig.objects.get_or_create(
                config_key=config_data['config_key'],
                defaults=config_data
            )
            if created:
                self.stdout.write(f'  创建配置: {config.config_key}')
            else:
                self.stdout.write(f'  配置已存在: {config.config_key}')
