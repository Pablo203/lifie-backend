from django.contrib.auth.models import User
from django.core.cache import cache
from ..constants import CacheModules, CacheTypes
from typing import Any

class CacheService:
    def __init__(self, user: User, cache_module: CacheModules, cache_type: CacheTypes) -> None:
        self.user = user
        self.cache_type = cache_type
        self.cache_module = cache_module
        self.cache_key = self.get_cache_key()

    def get_cache_key(self) -> None:
        return f'user_{self.cache_module}_{self.cache_type}:{self.user.username}'
    
    def get_data_from_cache(self) -> Any:
        return cache.get(self.cache_key)
    
    def set_data_to_cache(self, data: Any, timeout: int | None=None) -> None:
        cache.set(self.cache_key, data, timeout=timeout)

    def clear_cache_data_by_key(self) -> None:
        cache.delete(self.cache_key)