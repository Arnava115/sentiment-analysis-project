import logging
import httpx
from typing import List, Dict, Any, Optional
from app.models.search import Venue, EnhancedSearchParams

logger = logging.getLogger(__name__)

class VenueService:
    """Service for interacting with the external venue API"""
    
    def __init__(self, venue_api_url: str, cache_manager=None):
        self.venue_api_url = venue_api_url.rstrip('/')
        logger.info(f"VenueService initialized with API URL: {self.venue_api_url}")
    
    async def search_venues(self, params: EnhancedSearchParams, limit: int = 20, offset: int = 0) -> List[Venue]:
        """Search venues using enhanced parameters"""
        try:
            logger.info(f"Building search parameters for query: {params}")
            search_params = self._build_search_params(params, limit, offset)
            logger.debug(f"Search parameters: {search_params}")
            
            logger.info("Requesting venues from external API...")
            venues = await self._fetch_venues_from_api(search_params)
            logger.info(f"Received {len(venues)} venues from API")
            return venues
        except Exception as e:
            logger.exception(f"Error searching venues: {str(e)}")
            return []
    
    async def get_venue_by_id(self, venue_id: str) -> Optional[Venue]:
        """Get a specific venue by ID"""
        try:
            url = f"{self.venue_api_url}/{venue_id}"
            logger.info(f"Fetching venue by ID: {venue_id} from {url}")
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=30.0)
                if response.status_code == 200:
                    venue_data = response.json()
                    logger.debug(f"Venue data received: {venue_data}")
                    return self._convert_api_venue_to_model(venue_data)
                else:
                    logger.error(f"Error fetching venue {venue_id}: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            logger.exception(f"Error getting venue {venue_id}: {str(e)}")
            return None
    
    async def get_venues_by_ids(self, venue_ids: List[str]) -> List[Venue]:
        """Get multiple venues by their IDs"""
        venues = []
        for venue_id in venue_ids:
            venue = await self.get_venue_by_id(venue_id)
            if venue:
                venues.append(venue)
        logger.info(f"Fetched {len(venues)} venues by IDs")
        return venues
    
    def _build_search_params(self, params: EnhancedSearchParams, limit: int, offset: int) -> Dict[str, Any]:
        """Build search parameters for the venue API"""
        search_params = {}
        
        # Add location coordinates if available
        if params.location:
            # For now, using default coordinates from the API URL
            # In a real implementation, you'd geocode the location
            search_params["lat"] = 13.070813156075628
            search_params["lng"] = 77.59725489806418
        
        # Add radius if specified
        if params.radius:
            search_params["radius"] = params.radius
        
        # Add venue type/category if specified
        if params.categories:
            search_params["type"] = params.categories[0]  # Use first category
        
        # Add limit and offset
        search_params["limit"] = limit
        search_params["offset"] = offset
        
        logger.debug(f"Built search params: {search_params}")
        return search_params
    
    async def _fetch_venues_from_api(self, search_params: Dict[str, Any]) -> List[Venue]:
        """Fetch venues from the external API"""
        try:
            logger.info(f"Making GET request to {self.venue_api_url} with params: {search_params}")
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.venue_api_url,
                    params=search_params,
                    timeout=30.0
                )
                logger.info(f"Venue API response status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    logger.debug(f"Venue API response data: {data}")
                    
                    # Handle the API response format
                    if isinstance(data, list):
                        venues_data = data
                    elif isinstance(data, dict):
                        venues_data = data.get("venues", data.get("results", data.get("data", [])))
                    else:
                        logger.error(f"Unexpected API response format: {type(data)}")
                        return []
                    
                    venues = []
                    for venue_data in venues_data:
                        try:
                            venue = self._convert_api_venue_to_model(venue_data)
                            if venue:
                                venues.append(venue)
                        except Exception as e:
                            logger.warning(f"Error parsing venue data: {str(e)} | Data: {venue_data}")
                            continue
                    
                    logger.info(f"Parsed {len(venues)} venues from API response")
                    return venues
                else:
                    logger.error(f"Venue API error: {response.status_code} - {response.text}")
                    return []
        except httpx.TimeoutException:
            logger.error("Timeout while fetching venues from API")
            return []
        except Exception as e:
            logger.exception(f"Error fetching venues from API: {str(e)}")
            return []
    
    def _convert_api_venue_to_model(self, api_venue: Dict[str, Any]) -> Optional[Venue]:
        """Convert API venue format to our Venue model"""
        try:
            # Extract coordinates
            coordinates = api_venue.get("location", {}).get("coordinates", {})
            coords = coordinates.get("coordinates", [])
            
            # Extract contact info
            contact = api_venue.get("contact", {})
            
            # Extract tags and featured tag
            tags = api_venue.get("tags", [])
            featured_tag = api_venue.get("featuredTag", "")
            
            # Extract music info
            music_cards = api_venue.get("cards", {}).get("music", [])
            music_genres = [music.get("genre", "") for music in music_cards if music.get("genre") != "No Music"]
            
            # Extract drinks info
            drinks_cards = api_venue.get("cards", {}).get("drinks", [])
            drinks = [drink.get("name", "") for drink in drinks_cards if drink.get("available", False)]
            
            # Extract offers
            offers = api_venue.get("offers", [])
            offer_names = [offer.get("name", "") for offer in offers if offer.get("name")]
            
            # Combine all amenities: tags, music genres, drinks, offers, and featured tag
            amenities = []
            if tags:
                amenities.extend(tags)
            if music_genres:
                amenities.extend(music_genres)
            if drinks:
                amenities.extend(drinks)
            if offer_names:
                amenities.extend([f"Offer: {offer}" for offer in offer_names])
            if featured_tag:
                amenities.append(f"Featured: {featured_tag}")
            
            # Create enhanced description
            description_parts = []
            venue_type = api_venue.get("type", "")
            if venue_type:
                description_parts.append(venue_type)
            if featured_tag:
                description_parts.append(f"Featured: {featured_tag}")
            if tags:
                description_parts.append(f"Tags: {', '.join(tags)}")
            if drinks:
                description_parts.append(f"Serving: {', '.join(drinks)}")
            if offer_names:
                description_parts.append(f"Offers: {', '.join(offer_names)}")
            
            description = " - ".join(description_parts) if description_parts else "Venue"
            
            # Extract availability and crowd info
            availability = {
                "crowdLevel": api_venue.get("crowdLevel", ""),
                "waitingTime": api_venue.get("waitingTime", ""),
                "venueStatus": api_venue.get("venueStatus", ""),
                "lastVibePostedAt": api_venue.get("lastVibePostedAt"),
                "autoPopulated": api_venue.get("autoPopulated", False),
                "vibeCheckPartner": api_venue.get("vibeCheckPartner", False)
            }
            
            # Add offers to availability if available
            if offers:
                availability["offers"] = offers
            
            return Venue(
                id=api_venue.get("id", ""),
                name=api_venue.get("name", ""),
                description=description,
                address=api_venue.get("location", {}).get("address", ""),
                city="Bengaluru",  # Default city
                state="Karnataka",  # Default state
                country="India",    # Default country
                latitude=coords[1] if len(coords) > 1 else None,
                longitude=coords[0] if len(coords) > 0 else None,
                phone=contact.get("phone", ""),
                email=contact.get("email", ""),
                website=api_venue.get("location", {}).get("mapsUri", ""),
                capacity=None,  # Not available in API
                amenities=amenities if amenities else None,
                categories=[api_venue.get("type", "")],
                price_range=None,  # Not available in API
                rating=api_venue.get("placeRating", 0.0),
                images=[],  # Not available in API
                availability=availability,
                created_at=api_venue.get("createdOn"),
                updated_at=api_venue.get("updatedOn")
            )
        except Exception as e:
            logger.error(f"Error converting API venue to model: {str(e)} | Data: {api_venue}")
            return None
    
    async def health_check(self) -> bool:
        """Check if the venue API is healthy"""
        try:
            logger.info(f"Checking health of venue API at {self.venue_api_url}")
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.venue_api_url,
                    timeout=10.0
                )
                healthy = response.status_code == 200
                logger.info(f"Venue API health check status: {response.status_code}, healthy={healthy}")
                return healthy
        except Exception as e:
            logger.exception(f"Venue API health check failed: {str(e)}")
            return False 