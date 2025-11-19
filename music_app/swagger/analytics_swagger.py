from drf_yasg.openapi import Parameter, IN_QUERY, IN_PATH
from drf_yasg.utils import swagger_auto_schema
import json

response_summary = {
    "message": [
        "Ok"
    ],
    "code": 200,
    "success": True,
    "data": {
        "total_users": 100,
        "total_activities": 5000,
        "total_recommendations": 2000,
        "total_plays": 3000,
        "total_likes": 1500,
        "total_skips": 500
    }
}

response_trends = {
    "message": [
        "Ok"
    ],
    "code": 200,
    "success": True,
    "data": {
        "trending_genres": [
            {"genre": "pop", "count": 500},
            {"genre": "rock", "count": 300}
        ],
        "trending_artists": [
            {"artist": "artist1", "count": 200},
            {"artist": "artist2", "count": 150}
        ]
    }
}

response_user_analytics = {
    "message": [
        "Ok"
    ],
    "code": 200,
    "success": True,
    "data": {
        "user_id": 1,
        "total_activities": 50,
        "total_plays": 30,
        "total_likes": 15,
        "total_skips": 5,
        "favorite_genres": ["pop", "rock"],
        "favorite_artists": ["artist1", "artist2"]
    }
}

response_unauthenticate = {
    "message": ["Authentication credentials were not provided."],
    "code": 403,
    "success": True,
    "data": {},
}

response_unauthorized = {"message": ["Unauthorized"], "code": 401, "success": True, "data": {}}

response_not_found = {"message": ["User not found"], "code": 404, "success": True, "data": {}}

swagger_auto_schema_summary = swagger_auto_schema(
    responses={
        '200': json.dumps(response_summary),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
    },
    operation_id='analytics summary',
    operation_description='API to get overall usage and engagement stats',
)

swagger_auto_schema_trends = swagger_auto_schema(
    responses={
        '200': json.dumps(response_trends),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
    },
    operation_id='analytics trends',
    operation_description='API to get trending genres or artists across all users',
)

swagger_auto_schema_user = swagger_auto_schema(
    manual_parameters=[
        Parameter('user_id', IN_PATH, description='User ID', type='int'),
    ],
    responses={
        '200': json.dumps(response_user_analytics),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '404': json.dumps(response_not_found),
    },
    operation_id='user analytics',
    operation_description='API to get user-specific engagement summary',
)

