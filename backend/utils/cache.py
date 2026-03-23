"""
缓存工具
"""

from django.core.cache import cache
from functools import wraps
import json


def cache_result(key_prefix, timeout=300):
    """
    缓存装饰器

    Args:
        key_prefix: 缓存键前缀
        timeout: 缓存超时时间（秒）

    Returns:
        装饰器函数
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{key_prefix}:{hash(str(args) + str(kwargs))}"

            # 尝试从缓存获取
            result = cache.get(cache_key)
            if result is not None:
                return result

            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout)
            return result

        return wrapper
    return decorator


def clear_cache_by_prefix(prefix):
    """
    清除指定前缀的缓存

    Args:
        prefix: 缓存键前缀
    """
    # Django默认缓存不支持前缀删除，需要使用Redis直接操作
    try:
        from django_redis import get_redis_connection
        conn = get_redis_connection('default')
        keys = conn.keys(f'*{prefix}*')
        if keys:
            conn.delete(*keys)
    except Exception:
        pass


def get_or_set_cache(key, callable_or_value, timeout=300):
    """
    获取缓存或设置缓存

    Args:
        key: 缓存键
        callable_or_value: 可调用对象或值
        timeout: 缓存超时时间

    Returns:
        缓存值
    """
    result = cache.get(key)
    if result is None:
        if callable(callable_or_value):
            result = callable_or_value()
        else:
            result = callable_or_value
        cache.set(key, result, timeout)
    return result
