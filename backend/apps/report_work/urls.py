"""
报工模块路由
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReportWorkViewSet

router = DefaultRouter()
router.register('', ReportWorkViewSet, basename='report-work')

urlpatterns = [
    path('', include(router.urls)),
]
