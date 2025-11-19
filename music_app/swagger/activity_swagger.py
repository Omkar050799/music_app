from drf_yasg.openapi import Parameter, IN_QUERY
from drf_yasg.utils import swagger_auto_schema
import json

response_post = {
    "message": [
        "Activity recorded successfully"
    ],
    "code": 201,
    "success": True,
    "data": {
        "id": 1,
        "user_id": 1,
        "song_id": "song123",
        "song_name": "Song Name",
        "artist_name": "Artist Name",
        "interaction_type": 1,
        "interaction_type_name": "play",
        "created_at": "2023-05-24T10:22:40.656038Z",
        "updated_at": "2023-05-24T10:22:40.656038Z"
    }
}

response_unauthenticate = {
    "message": ["Authentication credentials were not provided."],
    "code": 403,
    "success": True,
    "data": {},
}

response_unauthorized = {"message": ["Unauthorized"], "code": 401, "success": True, "data": {}}

response_bad_request = {"message": ["Invalid data"], "code": 400, "success": True, "data": {}}

swagger_auto_schema_post = swagger_auto_schema(
    responses={
        '201': json.dumps(response_post),
        '403': json.dumps(response_unauthenticate),
        '401': json.dumps(response_unauthorized),
        '400': json.dumps(response_bad_request),
    },
    operation_id='Record activity',
    operation_description='API to record user interaction with a song (play, like, skip)',
)

