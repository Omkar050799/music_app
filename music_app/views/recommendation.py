import json
import operator
from oauth2_provider.contrib.rest_framework import OAuth2Authentication
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count
from functools import reduce
from django.conf import settings
from simple_search import search_filter
from django.db import transaction
from django.utils import timezone

''' utility '''
from rest_apiresponse.apiresponse import ApiResponse

from utility.utils import CreateRetrieveUpdateViewSet, get_serielizer_error, get_pagination_resp, transform_list
from utility.constants import *

''' model imports '''
from ..models import User, Recommendation

''' serializers '''
from ..serializers.recommendation_serializer import RecommendationSerializer

''' cache service '''
from ..services.cache_service import RecommendationCacheService

class RecommendationView(CreateRetrieveUpdateViewSet, ApiResponse):
    serializer_class = RecommendationSerializer
    authentication_classes = [OAuth2Authentication, ]
    permission_classes = [IsAuthenticated]
    singular_name = 'Recommendation'
    model_class = Recommendation.objects

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except:
            return None

    def list(self, request, *args, **kwargs):
            '''
            :To get the cached recommendations for a user
            Checks Redis cache first, falls back to database if cache miss
            '''
            # capture data
            get_id = self.kwargs.get('user_id')
            
            user = self.get_object(get_id)
            if user is None:
                return ApiResponse.response_not_found(self, message='User not found')

            # Try to get from cache first
            cached_recommendations = RecommendationCacheService.get_user_recommendations(user.id)
            
            if cached_recommendations:
                # Return cached data
                # Apply pagination to cached data
                resp_data = get_pagination_resp(cached_recommendations, request)
                return ApiResponse.response_ok(self, data=resp_data.get('data'), paginator=resp_data.get('paginator'))
            
            # Cache miss - get from database
            queryset = self.model_class.filter(user=user).order_by('-created_at')
            
            # Convert to list for pagination
            recommendations_list = list(queryset)
            recommendations_dicts = [Recommendation.to_dict(rec) for rec in recommendations_list]
            
            # Cache the results for future requests
            if recommendations_dicts:
                RecommendationCacheService.set_user_recommendations(user.id, recommendations_dicts)
            
            # If no recommendations found, suggest refreshing
            if not recommendations_dicts:
                return ApiResponse.response_ok(
                    self, 
                    data=[], 
                    paginator={"total_count": 0, "total_pages": 1, "current_page": 1, "limit": 10},
                    message="No recommendations found. Please trigger a refresh using POST /recommendations/{user_id}/refresh/"
                )
            
            resp_data = get_pagination_resp(recommendations_dicts, request)

            return ApiResponse.response_ok(self, data=resp_data.get('data'), paginator=resp_data.get('paginator'))

    def create(self, request, *args, **kwargs):
            '''
            :To trigger refresh of Spotify-based song recommendations (async task)
            '''
            get_id = self.kwargs.get('user_id')
            
            user = self.get_object(get_id)
            if user is None:
                return ApiResponse.response_not_found(self, message='User not found')

            # Invalidate cache for this user
            RecommendationCacheService.invalidate_user_recommendations(user.id)
            
            # Mark existing recommendations as needing refresh
            self.model_class.filter(user=user).update(is_refreshed=False, refreshed_at=None)
            
            # Trigger async Celery task to fetch new recommendations
            from ..tasks import fetch_user_recommendations
            fetch_user_recommendations.delay(user.id)
            
            return ApiResponse.response_ok(self, message='Recommendation refresh triggered successfully. Recommendations will be updated shortly.')

    # Generate the response
    def transform_single(self, instance):
        resp_dict = Recommendation.to_dict(instance)
        return resp_dict

