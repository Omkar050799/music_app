from rest_framework import serializers
from ..models import Activity

class ActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = ['user', 'song_id', 'song_name', 'artist_name', 'interaction_type']

