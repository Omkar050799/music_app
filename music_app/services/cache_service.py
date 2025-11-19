"""
Caching service for user recommendations
Uses Redis to cache recommendations and reduce Spotify API calls
"""
from django.core.cache import cache
from django.conf import settings
from typing import List, Dict, Optional
import logging
import json

logger = logging.getLogger(__name__)


class RecommendationCacheService:
    """
    Service for caching user recommendations in Redis
    """
    
    CACHE_PREFIX = getattr(settings, 'RECOMMENDATION_CACHE_PREFIX', 'user_recommendations')
    CACHE_TIMEOUT = getattr(settings, 'RECOMMENDATION_CACHE_TIMEOUT', 86400)  # 24 hours
    
    @classmethod
    def get_cache_key(cls, user_id: int) -> str:
        """
        Generate cache key for user recommendations
        
        Args:
            user_id: User ID
        
        Returns:
            Cache key string
        """
        return f"{cls.CACHE_PREFIX}:{user_id}"
    
    @classmethod
    def get_user_recommendations(cls, user_id: int) -> Optional[List[Dict]]:
        """
        Get cached recommendations for a user
        
        Args:
            user_id: User ID
        
        Returns:
            List of recommendation dictionaries or None if not cached
        """
        try:
            cache_key = cls.get_cache_key(user_id)
            cached_data = cache.get(cache_key)
            
            if cached_data:
                logger.info(f"Cache hit for user {user_id}")
                return cached_data
            else:
                logger.info(f"Cache miss for user {user_id}")
                return None
        except Exception as e:
            logger.error(f"Error getting cache for user {user_id}: {str(e)}")
            return None
    
    @classmethod
    def set_user_recommendations(cls, user_id: int, recommendations: List[Dict], timeout: int = None) -> bool:
        """
        Cache recommendations for a user
        
        Args:
            user_id: User ID
            recommendations: List of recommendation dictionaries
            timeout: Cache timeout in seconds (defaults to RECOMMENDATION_CACHE_TIMEOUT)
        
        Returns:
            True if cached successfully, False otherwise
        """
        try:
            cache_key = cls.get_cache_key(user_id)
            timeout = timeout or cls.CACHE_TIMEOUT
            
            cache.set(cache_key, recommendations, timeout)
            logger.info(f"Cached {len(recommendations)} recommendations for user {user_id} (TTL: {timeout}s)")
            return True
        except Exception as e:
            logger.error(f"Error caching recommendations for user {user_id}: {str(e)}")
            return False
    
    @classmethod
    def invalidate_user_recommendations(cls, user_id: int) -> bool:
        """
        Invalidate (delete) cached recommendations for a user
        
        Args:
            user_id: User ID
        
        Returns:
            True if invalidated successfully, False otherwise
        """
        try:
            cache_key = cls.get_cache_key(user_id)
            cache.delete(cache_key)
            logger.info(f"Invalidated cache for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error invalidating cache for user {user_id}: {str(e)}")
            return False
    
    @classmethod
    def invalidate_all_recommendations(cls) -> bool:
        """
        Invalidate all cached recommendations (use with caution)
        
        Returns:
            True if invalidated successfully, False otherwise
        """
        try:
            # This is a simple implementation - in production, you might want to track keys
            # or use cache.clear() if you're using a dedicated Redis DB for caching
            cache.clear()
            logger.info("Invalidated all recommendation caches")
            return True
        except Exception as e:
            logger.error(f"Error invalidating all caches: {str(e)}")
            return False
    
    @classmethod
    def get_cache_info(cls, user_id: int) -> Dict:
        """
        Get cache information for a user (for debugging/monitoring)
        
        Args:
            user_id: User ID
        
        Returns:
            Dictionary with cache information
        """
        try:
            cache_key = cls.get_cache_key(user_id)
            # Note: django-redis doesn't provide TTL directly via standard cache API
            # You might need to use redis client directly for more detailed info
            cached_data = cache.get(cache_key)
            
            return {
                'user_id': user_id,
                'cache_key': cache_key,
                'is_cached': cached_data is not None,
                'recommendation_count': len(cached_data) if cached_data else 0
            }
        except Exception as e:
            logger.error(f"Error getting cache info for user {user_id}: {str(e)}")
            return {
                'user_id': user_id,
                'error': str(e)
            }

