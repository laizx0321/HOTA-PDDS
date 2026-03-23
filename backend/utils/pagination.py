"""
自定义分页器
"""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardResultsSetPagination(PageNumberPagination):
    """
    标准分页器
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 1000

    def get_paginated_response(self, data):
        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'count': self.page.paginator.count,
                'total_pages': self.page.paginator.num_pages,
                'current_page': self.page.number,
                'page_size': self.page_size,
                'results': data
            }
        })


class LargeResultsSetPagination(PageNumberPagination):
    """
    大数据量分页器
    """
    page_size = 100
    page_size_query_param = 'page_size'
    max_page_size = 1000
