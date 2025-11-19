from django.db import models
from ..model.base import Base
from ..model.users import User

class Recommendation(Base):
    ''' Model Fields '''
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    song_id = models.CharField(max_length=200, db_index=True)
    song_name = models.CharField(max_length=500, null=True, blank=True)
    artist_name = models.CharField(max_length=500, null=True, blank=True)
    genre = models.CharField(max_length=200, null=True, blank=True)
    spotify_id = models.CharField(max_length=200, null=True, blank=True)
    is_refreshed = models.BooleanField(default=False)
    refreshed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'recommendation'

    def __str__(self):
        return str(self.pk)
    
    @staticmethod
    def to_dict(instance):
        resp_dict = dict()
        resp_dict['id'] = instance.id
        resp_dict['user_id'] = instance.user.id
        resp_dict['song_id'] = instance.song_id
        resp_dict['song_name'] = instance.song_name
        resp_dict['artist_name'] = instance.artist_name
        resp_dict['genre'] = instance.genre
        resp_dict['spotify_id'] = instance.spotify_id
        resp_dict['is_refreshed'] = instance.is_refreshed
        resp_dict['refreshed_at'] = instance.refreshed_at
        resp_dict['created_at'] = instance.created_at
        resp_dict['updated_at'] = instance.updated_at
        return resp_dict

