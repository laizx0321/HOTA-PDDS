"""
系统健康检查视图
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone
from django.db import connection


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    健康检查接口
    """
    try:
        # 检查数据库连接
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')

        return Response({
            'status': 'ok',
            'timestamp': timezone.now().isoformat(),
            'services': {
                'database': 'ok',
            }
        })
    except Exception as e:
        return Response({
            'status': 'error',
            'timestamp': timezone.now().isoformat(),
            'error': str(e)
        }, status=500)
