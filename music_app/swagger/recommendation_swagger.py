from drf_yasg.openapi import Parameter, IN_QUERY, IN_PATH
from drf_yasg.utils import swagger_auto_schema
import json

response_list = {
    "message": [
        "Ok"
    ],
    "code": 200,
    "success": True,
    "data": [
        {
            "id": 1,
            "user_id": 1,
            "song_id": "song123",
            "song_name": "Song Name",
            "artist_name": "Artist Name",
            "genre": "pop",
            "spotify_id": "spotify123",
            "is_refreshed": True,
            "refreshed_at": "2023-05-24T10:22:40.656038Z",
            "created_at": "2023-05-24T10:22:40.656038Z",
            "updated_at": "2023-05-24T10:47:52.854038Z"
        }
    ],
    "paginator": {
        "total_count": 1,
        "total_pages": 1,
        "current_page": 1,
        "limit": 10
    }
}

response_refresh = {
    "message": [
        "Recommendation refresh triggered successfully"
    ],
    "code": 200,
    "success": True,
    "data": {}
}

response_unauthenticate = {
    "message": ["Authentication credentials were not provided."],
    "code": 403,
    "success": True,
    "data": {},
}

response_unauthorized = {"message": ["Unauthorized"], "code": 401, "success": True, "data": {}}

response_not_found = {"message": ["User not found"], "code": 404, "success": True, "data": {}}

swagger_auto_schema_list = swagger_auto_schema(
    manual_parameters=[
        Parameter('user_id', IN_PATH, description='User ID', type='int'),
        Parameter('page', IN_QUERY, description='page no. paramater', type='int'),
        Parameter('limit', IN_QUERY, description='limit paramater', type='int'),
    ],
    responses={
        '200': json.dumps(response_list),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '404': json.dumps(response_not_found),
    },
    operation_id='list recommendations',
    operation_description='API to list cached recommendations for a user',
)

swagger_auto_schema_refresh = swagger_auto_schema(
    manual_parameters=[
        Parameter('user_id', IN_PATH, description='User ID', type='int'),
    ],
    responses={
        '200': json.dumps(response_refresh),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '404': json.dumps(response_not_found),
    },
    operation_id='refresh recommendations',
    operation_description='API to trigger async refresh of Spotify-based song recommendations',
)

