from django.db import models
from ..model.base import Base
from ..model.users import User

class Activity(Base):
    ''' Model Fields '''
    
    INTERACTION_CHOICES = ((1, 'play'), (2, 'like'), (3, 'skip'))
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    song_id = models.CharField(max_length=200, db_index=True)
    song_name = models.CharField(max_length=500, null=True, blank=True)
    artist_name = models.CharField(max_length=500, null=True, blank=True)
    interaction_type = models.PositiveSmallIntegerField(choices=INTERACTION_CHOICES, default=1)

    class Meta:
        db_table = 'activity'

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
        resp_dict['interaction_type'] = instance.interaction_type
        resp_dict['interaction_type_name'] = instance.get_interaction_type_display()
        resp_dict['created_at'] = instance.created_at
        resp_dict['updated_at'] = instance.updated_at
        return resp_dict

