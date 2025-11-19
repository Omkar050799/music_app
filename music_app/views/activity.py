import json
import operator
from oauth2_provider.contrib.rest_framework import OAuth2Authentication
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from functools import reduce
from django.conf import settings
from simple_search import search_filter
from django.db import transaction

''' utility '''
from rest_apiresponse.apiresponse import ApiResponse

from utility.utils import CreateRetrieveUpdateViewSet, get_serielizer_error, get_pagination_resp, transform_list
from utility.constants import *

''' model imports '''
from ..models import User, Activity

''' serializers '''
from ..serializers.activity_serializer import ActivitySerializer

class ActivityView(CreateRetrieveUpdateViewSet, ApiResponse):
    serializer_class = ActivitySerializer
    authentication_classes = [OAuth2Authentication, ]
    permission_classes = [IsAuthenticated]
    singular_name = 'Activity'
    model_class = Activity.objects

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except:
            return None

    @transaction.atomic()
    def create(self, request, *args, **kwargs):
            '''
            :To record a user's interaction with a song (e.g., play, like, skip)
            '''
            sp1 = transaction.savepoint()
        
            ''' capture data '''
            req_data = request.data.copy()
            
            required_filed = ['user', 'song_id', 'interaction_type']
            for key in required_filed:
                if not req_data.get(key):
                    return ApiResponse.response_bad_request(self, message=f"{key} is required")

            # Validate interaction_type
            interaction_type = req_data.get('interaction_type')
            if interaction_type not in [1, 2, 3]:
                return ApiResponse.response_bad_request(self, message="Invalid interaction_type. Use 1 for play, 2 for like, 3 for skip")

            serializer = self.serializer_class(data=req_data)

            ''' validate serializer '''
            if serializer.is_valid():
                serializer.save()
                serializer_instance = serializer.instance
                
                transaction.savepoint_commit(sp1)
                return ApiResponse.response_created(self, data=self.transform_single(serializer_instance),
                                                    message=self.singular_name + ' recorded successfully.')

            ''' serializer error '''
            error_resp = get_serielizer_error(serializer)
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_bad_request(self, message=error_resp)

    # Generate the response
    def transform_single(self, instance):
        resp_dict = Activity.to_dict(instance)
        return resp_dict

