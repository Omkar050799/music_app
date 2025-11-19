from rest_framework import serializers
from ..models import Recommendation

class RecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recommendation
        fields = ['user', 'song_id', 'song_name', 'artist_name', 'genre', 'spotify_id']

