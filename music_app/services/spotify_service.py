"""
Spotify API Integration Service
Handles authentication and fetching recommendations from Spotify Web API
"""
import requests
import base64
from django.conf import settings
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class SpotifyService:
    """
    Service class for interacting with Spotify Web API
    """
    
    SPOTIFY_AUTH_URL = "https://accounts.spotify.com/api/token"
    SPOTIFY_API_BASE_URL = "https://api.spotify.com/v1"
    
    def __init__(self):
        self.client_id = getattr(settings, 'SPOTIFY_CLIENT_ID', None)
        self.client_secret = getattr(settings, 'SPOTIFY_CLIENT_SECRET', None)
        self.access_token = None
        
        # Remove any default placeholder values
        if self.client_id in ['your_spotify_client_id_here', '']:
            self.client_id = None
        if self.client_secret in ['your_spotify_client_secret_here', '']:
            self.client_secret = None
        
        if not self.client_id or not self.client_secret:
            logger.warning("Spotify credentials not configured. Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET in settings or .env file.")
            logger.warning(f"Client ID present: {bool(self.client_id)}, Client Secret present: {bool(self.client_secret)}")
    
    def _get_access_token(self) -> Optional[str]:
        """
        Get Spotify access token using Client Credentials flow
        Returns access token or None if authentication fails
        """
        if not self.client_id or not self.client_secret:
            logger.error("Spotify credentials are missing - cannot get access token")
            return None
            
        try:
            # Encode credentials
            credentials = f"{self.client_id}:{self.client_secret}"
            encoded_credentials = base64.b64encode(credentials.encode()).decode()
            
            headers = {
                'Authorization': f'Basic {encoded_credentials}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            data = {'grant_type': 'client_credentials'}
            response = requests.post(self.SPOTIFY_AUTH_URL, headers=headers, data=data, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Spotify token request failed: {response.status_code}")
                try:
                    error_json = response.json()
                    error_message = error_json.get('error_description', error_json.get('error', 'Unknown error'))
                    logger.error(f"Spotify error: {error_message}")
                except:
                    logger.error(f"Error response: {response.text[:200]}")
                return None
            
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            if self.access_token:
                logger.info("Successfully obtained Spotify access token")
                return self.access_token
            else:
                logger.error("Access token not found in Spotify response")
                return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get Spotify access token: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting access token: {str(e)}")
            return None
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """
        Make authenticated request to Spotify API
        """
        if not self.access_token:
            self._get_access_token()
        
        if not self.access_token:
            logger.error("No access token available for Spotify API request")
            return None
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        url = f"{self.SPOTIFY_API_BASE_URL}/{endpoint}"
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code != 200:
                # Try refreshing token if 401
                if response.status_code == 401:
                    self._get_access_token()
                    if self.access_token:
                        headers['Authorization'] = f'Bearer {self.access_token}'
                        response = requests.get(url, headers=headers, params=params, timeout=10)
                        if response.status_code == 200:
                            return response.json()
                return None
            
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Spotify API request failed: {str(e)}")
            return None
    
    def get_recommendations(
        self, 
        seed_genres: List[str] = None,
        seed_artists: List[str] = None,
        seed_tracks: List[str] = None,
        limit: int = 20,
        **kwargs
    ) -> Optional[List[Dict]]:
        """
        Get track recommendations from Spotify
        Uses search endpoint as fallback since recommendations endpoint requires quota extension
        
        Args:
            seed_genres: List of genre names (max 5)
            seed_artists: List of artist names (max 5)
            seed_tracks: List of track IDs (max 5) - not used in fallback
            limit: Number of recommendations (1-100, default 20)
            **kwargs: Additional parameters (not used in fallback)
        
        Returns:
            List of recommended tracks or None if request fails
        """
        # Try recommendations endpoint first (may return 404 for development apps)
        params = {'limit': min(max(limit, 1), 100)}
        
        if seed_genres and len(seed_genres) > 0:
            params['seed_genres'] = ','.join(seed_genres[:5])
        elif seed_artists and len(seed_artists) > 0:
            params['seed_artists'] = ','.join(seed_artists[:5])
        elif seed_tracks and len(seed_tracks) > 0:
            params['seed_tracks'] = ','.join(seed_tracks[:5])
        else:
            params['seed_genres'] = 'pop,rock'
        
        response = self._make_request('recommendations', params=params)
        if response and 'tracks' in response:
            return response['tracks']
        
        # Fallback to search endpoint (recommendations endpoint unavailable)
        return self._get_recommendations_fallback(seed_genres=seed_genres, seed_artists=seed_artists, limit=limit)
    
    def _get_recommendations_fallback(
        self,
        seed_genres: List[str] = None,
        seed_artists: List[str] = None,
        limit: int = 20
    ) -> Optional[List[Dict]]:
        """
        Fallback method: Use search endpoint to find tracks when recommendations endpoint is unavailable
        """
        tracks = []
        
        # Search by genre
        if seed_genres and len(seed_genres) > 0:
            tracks_per_genre = max(limit // len(seed_genres), 5)
            for genre in seed_genres[:3]:
                query = f"genre:{genre} year:2020-2024"
                genre_tracks = self.search_tracks(query, limit=min(tracks_per_genre, 20))
                if genre_tracks:
                    tracks.extend(genre_tracks)
                    if len(tracks) >= limit:
                        break
                
                # Try without year filter if needed
                if len(tracks) < limit:
                    more_tracks = self.search_tracks(f"genre:{genre}", limit=min(tracks_per_genre, 20))
                    if more_tracks:
                        existing_ids = {t.get('id') for t in tracks}
                        for track in more_tracks:
                            if track.get('id') not in existing_ids:
                                tracks.append(track)
                                if len(tracks) >= limit:
                                    break
        
        # Search by artist if needed
        if len(tracks) < limit and seed_artists and len(seed_artists) > 0:
            tracks_per_artist = max((limit - len(tracks)) // len(seed_artists), 3)
            for artist in seed_artists[:3]:
                artist_tracks = self.search_tracks(f"artist:{artist}", limit=min(tracks_per_artist, 20))
                if artist_tracks:
                    existing_ids = {t.get('id') for t in tracks}
                    for track in artist_tracks:
                        if track.get('id') not in existing_ids:
                            tracks.append(track)
                            if len(tracks) >= limit:
                                break
                    if len(tracks) >= limit:
                        break
        
        # Fallback to popular music
        if len(tracks) == 0:
            popular_tracks = self.search_tracks("year:2024", limit=limit)
            if popular_tracks:
                tracks = popular_tracks
        
        # Remove duplicates
        seen_ids = set()
        unique_tracks = []
        for track in tracks:
            track_id = track.get('id')
            if track_id and track_id not in seen_ids:
                seen_ids.add(track_id)
                unique_tracks.append(track)
                if len(unique_tracks) >= limit:
                    break
        
        return unique_tracks if unique_tracks else None
    
    def search_tracks(self, query: str, limit: int = 20) -> Optional[List[Dict]]:
        """
        Search for tracks on Spotify
        
        Args:
            query: Search query string
            limit: Number of results (1-50, default 20)
        
        Returns:
            List of tracks or None if request fails
        """
        params = {
            'q': query,
            'type': 'track',
            'limit': min(max(limit, 1), 50)
        }
        
        response = self._make_request('search', params=params)
        
        if response and 'tracks' in response and 'items' in response['tracks']:
            return response['tracks']['items']
        return None
    
    def get_track_details(self, track_id: str) -> Optional[Dict]:
        """
        Get detailed information about a track
        
        Args:
            track_id: Spotify track ID
        
        Returns:
            Track details or None if request fails
        """
        return self._make_request(f'tracks/{track_id}')
    
    def format_track_for_recommendation(self, track: Dict) -> Dict:
        """
        Format Spotify track data for our Recommendation model
        
        Args:
            track: Track data from Spotify API
        
        Returns:
            Formatted dictionary with song_id, song_name, artist_name, genre, spotify_id
        """
        track_info = {
            'song_id': track.get('id', ''),
            'song_name': track.get('name', ''),
            'spotify_id': track.get('id', ''),
            'genre': None,
            'artist_name': None
        }
        
        # Extract artist names
        artists = track.get('artists', [])
        if artists:
            track_info['artist_name'] = ', '.join([artist.get('name', '') for artist in artists])
        
        # Extract genre from album or use default
        album = track.get('album', {})
        if album:
            # Spotify doesn't provide genre in track/album, so we'll use a default or leave None
            # In production, you might want to fetch artist genres separately
            pass
        
        return track_info

