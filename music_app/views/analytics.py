import json
import operator
from oauth2_provider.contrib.rest_framework import OAuth2Authentication
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count
from functools import reduce
from django.conf import settings
from collections import Counter

''' utility '''
from rest_apiresponse.apiresponse import ApiResponse

from utility.utils import CreateRetrieveUpdateViewSet
from utility.constants import *

''' model imports '''
from ..models import User, Activity, Recommendation

class AnalyticsView(CreateRetrieveUpdateViewSet, ApiResponse):
    authentication_classes = [OAuth2Authentication, ]
    permission_classes = [IsAuthenticated]
    singular_name = 'Analytics'

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except:
            return None

    def list(self, request, *args, **kwargs):
            '''
            :To get overall usage and engagement stats
            '''
            total_users = User.objects.filter(status=STATUS_ACTIVE).count()
            total_activities = Activity.objects.count()
            total_recommendations = Recommendation.objects.count()
            total_plays = Activity.objects.filter(interaction_type=1).count()
            total_likes = Activity.objects.filter(interaction_type=2).count()
            total_skips = Activity.objects.filter(interaction_type=3).count()

            data = {
                'total_users': total_users,
                'total_activities': total_activities,
                'total_recommendations': total_recommendations,
                'total_plays': total_plays,
                'total_likes': total_likes,
                'total_skips': total_skips
            }

            return ApiResponse.response_ok(self, data=data)

    def retrieve(self, request, *args, **kwargs):
            '''
            :To get trending genres or artists across all users
            '''
            # Get trending genres from recommendations
            recommendations = Recommendation.objects.exclude(genre__isnull=True).exclude(genre='')
            genre_list = [rec.genre for rec in recommendations if rec.genre]
            genre_counter = Counter(genre_list)
            trending_genres = [{'genre': genre, 'count': count} for genre, count in genre_counter.most_common(10)]

            # Get trending artists from activities
            activities = Activity.objects.exclude(artist_name__isnull=True).exclude(artist_name='')
            artist_list = [act.artist_name for act in activities if act.artist_name]
            artist_counter = Counter(artist_list)
            trending_artists = [{'artist': artist, 'count': count} for artist, count in artist_counter.most_common(10)]

            data = {
                'trending_genres': trending_genres,
                'trending_artists': trending_artists
            }

            return ApiResponse.response_ok(self, data=data)

    def partial_update(self, request, *args, **kwargs):
            '''
            :To get user-specific engagement summary
            '''
            get_id = self.kwargs.get('user_id')
            
            user = self.get_object(get_id)
            if user is None:
                return ApiResponse.response_not_found(self, message='User not found')

            user_activities = Activity.objects.filter(user=user)
            total_activities = user_activities.count()
            total_plays = user_activities.filter(interaction_type=1).count()
            total_likes = user_activities.filter(interaction_type=2).count()
            total_skips = user_activities.filter(interaction_type=3).count()

            # Get favorite genres from recommendations
            recommendations = Recommendation.objects.filter(user=user).exclude(genre__isnull=True).exclude(genre='')
            genre_list = [rec.genre for rec in recommendations if rec.genre]
            genre_counter = Counter(genre_list)
            favorite_genres = [genre for genre, count in genre_counter.most_common(5)]

            # Get favorite artists
            activities = user_activities.exclude(artist_name__isnull=True).exclude(artist_name='')
            artist_list = [act.artist_name for act in activities if act.artist_name]
            artist_counter = Counter(artist_list)
            favorite_artists = [artist for artist, count in artist_counter.most_common(5)]

            data = {
                'user_id': user.id,
                'total_activities': total_activities,
                'total_plays': total_plays,
                'total_likes': total_likes,
                'total_skips': total_skips,
                'favorite_genres': favorite_genres,
                'favorite_artists': favorite_artists
            }

            return ApiResponse.response_ok(self, data=data)

