"""
一键启动所有服务

使用方法：
    python manage.py start_all

启动服务：
    - Django 开发服务器 (端口 8000)
    - Celery Worker (异步任务执行)
    - Celery Beat (定时任务调度)

按 Ctrl+C 停止所有服务
"""

import os
import sys
import signal
import subprocess
import time

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = '一键启动 Django + Celery Worker + Celery Beat'

    def add_arguments(self, parser):
        parser.add_argument(
            '--port',
            type=int,
            default=8000,
            help='Django 服务端口 (默认: 8000)',
        )
        parser.add_argument(
            '--no-celery',
            action='store_true',
            help='不启动 Celery 服务',
        )

    def handle(self, *args, **options):
        port = options['port']
        no_celery = options['no_celery']

        processes = []

        def signal_handler(sig, frame):
            self.stdout.write(self.style.WARNING('\n正在停止所有服务...'))
            for proc in processes:
                if proc.poll() is None:
                    proc.terminate()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        self.stdout.write(self.style.SUCCESS('=' * 50))
        self.stdout.write(self.style.SUCCESS('  HOTA-PDDS 一键启动'))
        self.stdout.write(self.style.SUCCESS('=' * 50))

        # 启动 Celery Worker
        if not no_celery:
            self.stdout.write(self.style.HTTP_INFO('\n[1/3] 启动 Celery Worker...'))
            worker_proc = subprocess.Popen(
                [sys.executable, '-m', 'celery', '-A', 'config', 'worker', '-l', 'info', '-P', 'solo'],
                stdout=sys.stdout,
                stderr=sys.stderr,
            )
            processes.append(worker_proc)
            time.sleep(2)

            # 启动 Celery Beat
            self.stdout.write(self.style.HTTP_INFO('[2/3] 启动 Celery Beat...'))
            beat_proc = subprocess.Popen(
                [sys.executable, '-m', 'celery', '-A', 'config', 'beat', '-l', 'info'],
                stdout=sys.stdout,
                stderr=sys.stderr,
            )
            processes.append(beat_proc)
            time.sleep(1)
        else:
            self.stdout.write(self.style.WARNING('\n跳过 Celery 服务'))

        # 启动 Django
        self.stdout.write(self.style.HTTP_INFO(f'\n[{"3/3" if not no_celery else "1/1"}] 启动 Django 服务 (端口 {port})...'))
        self.stdout.write(self.style.SUCCESS(f'\n前端访问: http://localhost:{port}'))
        self.stdout.write(self.style.SUCCESS(f'API 接口: http://localhost:{port}/api/v1/'))
        self.stdout.write(self.style.SUCCESS('\n按 Ctrl+C 停止所有服务\n'))

        django_proc = subprocess.Popen(
            [sys.executable, 'manage.py', 'runserver', f'0.0.0.0:{port}'],
            stdout=sys.stdout,
            stderr=sys.stderr,
        )
        processes.append(django_proc)

        # 等待所有进程
        try:
            for proc in processes:
                proc.wait()
        except KeyboardInterrupt:
            signal_handler(signal.SIGINT, None)
