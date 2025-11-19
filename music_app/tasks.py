"""
Celery tasks for asynchronous operations
"""
from celery import shared_task
from django.utils import timezone
from django.conf import settings
import logging

from .models import User, Recommendation
from .services.spotify_service import SpotifyService
from .services.cache_service import RecommendationCacheService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def fetch_user_recommendations(self, user_id: int):
    """
    Fetch Spotify recommendations for a specific user asynchronously
    
    Args:
        user_id: ID of the user to fetch recommendations for
    
    Returns:
        Number of recommendations created
    """
    try:
        user = User.objects.get(id=user_id, status=1)  # status=1 is active
        
        # Initialize Spotify service
        spotify_service = SpotifyService()
        
        # Get user's activity to determine preferences
        user_activities = user.activities.all()
        
        # Extract genres and artists from user's activities and recommendations
        genres = []
        artist_ids = []
        
        # Get genres from existing recommendations
        existing_recs = Recommendation.objects.filter(user=user).exclude(genre__isnull=True).exclude(genre='')
        genres = list(set([rec.genre for rec in existing_recs if rec.genre]))[:5]
        
        # Get artists from activities
        activities = user_activities.exclude(artist_name__isnull=True).exclude(artist_name='')
        artist_names = list(set([act.artist_name for act in activities if act.artist_name]))[:5]
        
        # If no preferences found, use default genres
        if not genres:
            genres = ['pop', 'rock']
        
        # Fetch recommendations from Spotify
        # Try with genres first, and pass artist names for fallback search
        recommendations = spotify_service.get_recommendations(
            seed_genres=genres,
            seed_artists=artist_names if artist_names else None,
            limit=20
        )
        
        if not recommendations:
            logger.warning(f"No recommendations found for user {user_id}")
            return 0
        
        # Clear old recommendations that need refresh
        Recommendation.objects.filter(user=user, is_refreshed=False).delete()
        
        # Prepare recommendations for caching
        cached_recommendations = []
        
        # Create new recommendations
        created_count = 0
        for track in recommendations:
            track_info = spotify_service.format_track_for_recommendation(track)
            
            # Use first genre from seed if available
            if genres:
                track_info['genre'] = genres[0]
            
            # Create recommendation in database
            recommendation = Recommendation.objects.create(
                user=user,
                song_id=track_info.get('song_id', ''),
                song_name=track_info.get('song_name', ''),
                artist_name=track_info.get('artist_name', ''),
                genre=track_info.get('genre', ''),
                spotify_id=track_info.get('spotify_id', ''),
                is_refreshed=True,
                refreshed_at=timezone.now()
            )
            
            # Add to cache list
            cached_recommendations.append(Recommendation.to_dict(recommendation))
            created_count += 1
        
        # Cache the recommendations
        if cached_recommendations:
            RecommendationCacheService.set_user_recommendations(user_id, cached_recommendations)
        
        logger.info(f"Successfully created {created_count} recommendations for user {user_id} and cached them")
        return created_count
        
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found")
        return 0
    except Exception as e:
        logger.error(f"Error fetching recommendations for user {user_id}: {str(e)}")
        # Retry the task
        raise self.retry(exc=e, countdown=60)  # Retry after 60 seconds


@shared_task
def refresh_all_user_recommendations():
    """
    Periodically refresh recommendations for all active users
    This task should be scheduled to run periodically (e.g., daily)
    """
    try:
        active_users = User.objects.filter(status=1)  # status=1 is active
        total_users = active_users.count()
        logger.info(f"Starting refresh for {total_users} active users")
        
        refreshed_count = 0
        for user in active_users:
            try:
                # Invalidate cache for user
                RecommendationCacheService.invalidate_user_recommendations(user.id)
                
                # Mark recommendations as needing refresh
                Recommendation.objects.filter(user=user).update(
                    is_refreshed=False,
                    refreshed_at=None
                )
                
                # Trigger async task to fetch new recommendations
                fetch_user_recommendations.delay(user.id)
                refreshed_count += 1
            except Exception as e:
                logger.error(f"Error refreshing recommendations for user {user.id}: {str(e)}")
                continue
        
        logger.info(f"Triggered refresh for {refreshed_count} users")
        return refreshed_count
        
    except Exception as e:
        logger.error(f"Error in refresh_all_user_recommendations: {str(e)}")
        return 0

