import json
import operator
from oauth2_provider.contrib.rest_framework import OAuth2Authentication
from rest_framework.permissions import IsAuthenticated, AllowAny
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
from ..models import User

''' serializers '''
from ..serializers.user_serializer import UserSerializer

class UserProfileView(CreateRetrieveUpdateViewSet, ApiResponse):
    serializer_class = UserSerializer
    authentication_classes = [OAuth2Authentication, ]
    permission_classes = [IsAuthenticated]
    singular_name = 'User'
    model_class = User.objects
    
    search_fields = ['first_name', 'last_name', 'email', 'username']

    def get_permissions(self):
        """
        Allow unauthenticated access for user registration (create),
        but require authentication for retrieve and update operations.
        """
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_object(self, pk):
        try:
            return self.model_class.get(pk=pk)
        except:
            return None

    def retrieve(self, request, *args, **kwargs):
            '''
            :To get the single record
            '''
            # capture data
            get_id = self.kwargs.get('id')

            # process/format on data
            instance = self.get_object(get_id)
            if instance:
                resp_dict = self.transform_single(instance)

                # return success
                return ApiResponse.response_ok(self, data=resp_dict)

            return ApiResponse.response_not_found(self, message=self.singular_name + ' not found')

    @transaction.atomic()
    def create(self, request, *args, **kwargs):
            '''
            :To create a new user profile (public registration endpoint)
            '''
            sp1 = transaction.savepoint()
        
            ''' capture data '''
            req_data = request.data.copy()
            email = req_data.get('email')
            
            required_filed = ['first_name', 'email', 'password']
            for key in required_filed:
                if not req_data.get(key):
                    return ApiResponse.response_bad_request(self, message=f"{key} is required")
            
            # Check if user already exists
            if email:
                is_email_exist = self.model_class.filter(email=req_data.get('email')).first()
                if is_email_exist:
                    return ApiResponse.response_bad_request(self, message="User with this email already exists. Please use login or update endpoint.")
            
            # Check if username already exists
            username = req_data.get('username')
            if username:
                is_username_exist = self.model_class.filter(username=username).first()
                if is_username_exist:
                    return ApiResponse.response_bad_request(self, message="User with this username already exists.")
            
            # Create new user
            serializer = self.serializer_class(data=req_data)

            ''' validate serializer '''
            if serializer.is_valid():
                serializer.save()
                serializer_instance = serializer.instance
                
                transaction.savepoint_commit(sp1)
                return ApiResponse.response_created(self, data=self.transform_single(serializer_instance),
                                                    message=self.singular_name + ' created successfully.')

            ''' serializer error '''
            error_resp = get_serielizer_error(serializer)
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_bad_request(self, message=error_resp)

    @transaction.atomic()
    def partial_update(self, request, *args, **kwargs):
            '''
            :To update the existing record
            '''
            sp1 = transaction.savepoint()
        
            ''' capture data '''
            req_data = request.data
            get_id = self.kwargs.get('id')
            instance = self.get_object(get_id)

            email = req_data.get('email')

            if instance is None:
                return ApiResponse.response_not_found(self, message=self.singular_name + ' not found')

            if email:
                is_email_exist = self.model_class.filter(email=req_data.get('email')).exclude(id=get_id).first()
                if is_email_exist:
                    return ApiResponse.response_bad_request(self, message="Email is already exist")               

            ''' validate serializer '''
            serializer = self.serializer_class(instance, data=req_data, partial=True)
            if serializer.is_valid():
                serializer.save()
                serializer_instance = serializer.instance
                
                ''' success response '''
                response_data = self.transform_single(serializer_instance)
                transaction.savepoint_commit(sp1)

                return ApiResponse.response_ok(self, data=response_data, message=self.singular_name + ' updated')

            error_resp = get_serielizer_error(serializer)
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_bad_request(self, message=error_resp)

    # Generate the response
    def transform_single(self, instance):
        resp_dict = User.to_dict(instance)
        return resp_dict

