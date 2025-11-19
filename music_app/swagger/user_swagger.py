from drf_yasg.openapi import Parameter, IN_QUERY, IN_PATH
from drf_yasg.utils import swagger_auto_schema
import json

response_get = {
    "message": [
        "Ok"
    ],
    "code": 200,
    "success": True,
    "data": {
        "id": 1,
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "mobile": "1234567890",
        "username": "johndoe",
        "status": 1,
        "status_name": "active",
        "created_at": "2023-05-24T10:22:40.656038Z",
        "updated_at": "2023-05-24T10:47:52.854038Z"
    }
}

response_post = {
    "message": [
        "User created successfully."
    ],
    "code": 201,
    "success": True,
    "data": {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "mobile": "1234567890",
        "username": "johndoe"
    }
}

response_update = {
    "message": [
        "User updated"
    ],
    "code": 200,
    "success": True,
    "data": {
        "id": 1,
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com"
    }
}

response_unauthenticate = {
    "message": ["Authentication credentials were not provided."],
    "code": 403,
    "success": True,
    "data": {},
}

response_unauthorized = {"message": ["Unauthorized"], "code": 401, "success": True, "data": {}}

response_bad_request = {"message": ["Email is already exist"], "code": 400, "success": True, "data": {}}

response_not_found = {"message": ["User not found"], "code": 404, "success": True, "data": {}}

swagger_auto_schema = swagger_auto_schema(
    responses={
        '200': json.dumps(response_get),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '404': json.dumps(response_not_found),
    },
    operation_id='Fetch user',
    operation_description='API to fetch user profile',
)

swagger_auto_schema_post = swagger_auto_schema(
    responses={
        '201': json.dumps(response_post),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '400': json.dumps(response_bad_request),
    },
    operation_id='Create or update user',
    operation_description='API to create or update user profile',
)

swagger_auto_schema_update = swagger_auto_schema(
    responses={
        '200': json.dumps(response_update),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '400': json.dumps(response_bad_request),
        '404': json.dumps(response_not_found),
    },
    operation_id='update user',
    operation_description='API to update user profile',
)

