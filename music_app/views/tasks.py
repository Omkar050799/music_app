import operator
from django.db.models import Q
from functools import reduce
from django.db import transaction

from rest_apiresponse.apiresponse import ApiResponse

from utility.utils import (
    MultipleFieldPKModelMixin, 
    CreateRetrieveUpdateViewSet, 
    get_serielizer_error, 
    get_pagination_resp, 
    transform_list)

''' serializers '''
from ..serializers.task_serializer import TasksSerializer
from models import Task

class TasksView(MultipleFieldPKModelMixin, CreateRetrieveUpdateViewSet, ApiResponse):
    model_class = Task.objects
    serializer_class = TasksSerializer


    def create(self, request, *args, **kwargs):
        try:
            
            req_data = request.data.copy()
            

        except Exception as e:
            return 
    
    def update(self, request, *args, **kwargs):
        try:
            pass
        
        except Exception as e:
            return 
    
    def list(self, request, *args, **kwargs):
        try:
            pass
        
        except Exception as e:
            return
    
    def delete(self, request, *args, **kwargs):
        try:
            pass
        
        except Exception as e:
            return