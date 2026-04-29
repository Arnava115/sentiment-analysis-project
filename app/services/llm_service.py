import json
import logging
from typing import List, Dict, Any, Optional
from app.models.search import Venue, EnhancedSearchParams
import httpx
import asyncio

logger = logging.getLogger(__name__)

class LLMService:
    """Service for LLM-powered query enhancement and venue ranking"""
    
    def __init__(self, provider: str, openai_api_key: Optional[str] = None, anthropic_api_key: Optional[str] = None):
        self.provider = provider.lower()
        self.openai_api_key = openai_api_key
        self.anthropic_api_key = anthropic_api_key
        logger.info(f"LLMService initialized with provider: {self.provider}")
        if self.provider == "openai" and not openai_api_key:
            logger.warning("OpenAI API key not provided, LLM features will be disabled")
        elif self.provider == "anthropic" and not anthropic_api_key:
            logger.warning("Anthropic API key not provided, LLM features will be disabled")
    
    async def enhance_search_query(self, query: str) -> EnhancedSearchParams:
        logger.info(f"Enhancing search query with LLM: '{query}'")
        if not self._is_llm_available():
            logger.info("LLM not available, using fallback enhancement.")
            return self._fallback_enhancement(query)
        try:
            if self.provider == "openai":
                logger.info("Using OpenAI for query enhancement.")
                return await self._enhance_with_openai(query)
            elif self.provider == "anthropic":
                logger.info("Using Anthropic for query enhancement.")
                return await self._enhance_with_anthropic(query)
            else:
                logger.warning(f"Unsupported LLM provider: {self.provider}")
                return self._fallback_enhancement(query)
        except Exception as e:
            logger.exception(f"Error enhancing query with LLM: {str(e)}")
            return self._fallback_enhancement(query)
    
    async def rank_venues(self, query: str, venues: List[Venue]) -> List[Venue]:
        logger.info(f"Ranking {len(venues)} venues for query: '{query}'")
        if not self._is_llm_available() or not venues:
            logger.info("LLM not available or no venues to rank. Returning original list.")
            return venues
        try:
            if self.provider == "openai":
                logger.info("Using OpenAI for venue ranking.")
                return await self._rank_with_openai(query, venues)
            elif self.provider == "anthropic":
                logger.info("Using Anthropic for venue ranking.")
                return await self._rank_with_anthropic(query, venues)
            else:
                logger.warning(f"Unsupported LLM provider: {self.provider}")
                return venues
        except Exception as e:
            logger.exception(f"Error ranking venues with LLM: {str(e)}")
            return venues
    
    def _is_llm_available(self) -> bool:
        available = False
        if self.provider == "openai":
            available = bool(self.openai_api_key)
        elif self.provider == "anthropic":
            available = bool(self.anthropic_api_key)
        logger.debug(f"LLM availability for provider '{self.provider}': {available}")
        return available
    
    def _fallback_enhancement(self, query: str) -> EnhancedSearchParams:
        logger.info(f"Fallback enhancement for query: '{query}'")
        keywords = query.lower().split()
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        keywords = [word for word in keywords if word not in stop_words]
        return EnhancedSearchParams(
            keywords=keywords,
            location=None,
            capacity_min=None,
            capacity_max=None,
            price_range=None,
            amenities=[],
            categories=[],
            date_range=None,
            radius=None,
            sort_by="relevance",
            sort_order="desc"
        )
    
    async def _enhance_with_openai(self, query: str) -> EnhancedSearchParams:
        logger.info(f"Calling OpenAI API to enhance query: '{query}'")
        # Enhanced prompt for richer venue search extraction
        prompt = f"""
You are an expert assistant for a venue search engine. Your job is to extract structured search parameters from the following user query:

"{query}"

Extract as much relevant information as possible, even if it is implied. Use your world knowledge about venues, restaurants, bars, and events.

Return a JSON object with the following structure:
{{
    "keywords": ["important", "keywords", "from", "query"],
    "location": "city, area, or null",
    "capacity_min": minimum_capacity_number_or_null,
    "capacity_max": maximum_capacity_number_or_null,
    "price_range": "price range like $, $$, $$$ or null",
    "amenities": ["required amenities, e.g. wifi, parking, outdoor seating, live music, etc."],
    "categories": ["venue type(s), e.g. restaurant, bar, cafe, club, etc."],
    "serving": ["drinks or food items mentioned, e.g. coffee, cocktails, pizza"],
    "offers": ["any offers, deals, or discounts mentioned"],
    "featured_tag": "any special tag or highlight, e.g. 'Pet Friendly', 'Rooftop', or null",
    "tags": ["other relevant tags, e.g. 'Quiet', 'Family Friendly', 'Romantic'"],
    "date_range": {{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}} or null,
    "radius": radius_in_km_or_null,
    "sort_by": "relevance|rating|price|distance",
    "sort_order": "asc|desc"
}}

- Only include fields that are explicitly mentioned or can be reasonably inferred from the query.
- If a field is not relevant, set it to null or an empty list.
- Be concise and accurate.

Return only the JSON object, nothing else.
"""
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "max_tokens": 500
                },
                timeout=30.0
            )
            
            logger.info(f"OpenAI API response status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"OpenAI API response: {result}")
                content = result["choices"][0]["message"]["content"]
                try:
                    params_dict = json.loads(content)
                    logger.info(f"Parsed enhanced parameters from OpenAI: {params_dict}")
                    return EnhancedSearchParams(**params_dict)
                except (json.JSONDecodeError, ValueError) as e:
                    logger.error(f"Error parsing OpenAI response: {str(e)} | Content: {content}")
                    return self._fallback_enhancement(query)
            else:
                logger.error(f"OpenAI API error: {response.status_code} - {response.text}")
                return self._fallback_enhancement(query)
    
    async def _enhance_with_anthropic(self, query: str) -> EnhancedSearchParams:
        logger.info(f"Calling Anthropic API to enhance query: '{query}'")
        # Enhanced prompt for richer venue search extraction
        prompt = f"""
You are an expert assistant for a venue search engine. Your job is to extract structured search parameters from the following user query:

"{query}"

Extract as much relevant information as possible, even if it is implied. Use your world knowledge about venues, restaurants, bars, and events.

Return a JSON object with the following structure:
{{
    "keywords": ["important", "keywords", "from", "query"],
    "location": "city, area, or null",
    "capacity_min": minimum_capacity_number_or_null,
    "capacity_max": maximum_capacity_number_or_null,
    "price_range": "price range like $, $$, $$$ or null",
    "amenities": ["required amenities, e.g. wifi, parking, outdoor seating, live music, etc."],
    "categories": ["venue type(s), e.g. restaurant, bar, cafe, club, etc."],
    "serving": ["drinks or food items mentioned, e.g. coffee, cocktails, pizza"],
    "offers": ["any offers, deals, or discounts mentioned"],
    "featured_tag": "any special tag or highlight, e.g. 'Pet Friendly', 'Rooftop', or null",
    "tags": ["other relevant tags, e.g. 'Quiet', 'Family Friendly', 'Romantic'"],
    "date_range": {{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}} or null,
    "radius": radius_in_km_or_null,
    "sort_by": "relevance|rating|price|distance",
    "sort_order": "asc|desc"
}}

- Only include fields that are explicitly mentioned or can be reasonably inferred from the query.
- If a field is not relevant, set it to null or an empty list.
- Be concise and accurate.

Return only the JSON object, nothing else.
"""
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.anthropic_api_key,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-3-sonnet-20240229",
                    "max_tokens": 500,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=30.0
            )
            logger.info(f"Anthropic API response status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"Anthropic API response: {result}")
                content = result["content"][0]["text"]
                try:
                    params_dict = json.loads(content)
                    logger.info(f"Parsed enhanced parameters from Anthropic: {params_dict}")
                    return EnhancedSearchParams(**params_dict)
                except (json.JSONDecodeError, ValueError) as e:
                    logger.error(f"Error parsing Anthropic response: {str(e)} | Content: {content}")
                    return self._fallback_enhancement(query)
            else:
                logger.error(f"Anthropic API error: {response.status_code} - {response.text}")
                return self._fallback_enhancement(query)
    
    async def _rank_with_openai(self, query: str, venues: List[Venue]) -> List[Venue]:
        logger.info(f"Calling OpenAI API to rank venues for query: '{query}'")
        venue_data = []
        for venue in venues:
            venue_data.append({
                "id": venue.id,
                "name": venue.name,
                "description": venue.description,
                "location": f"{venue.city}, {venue.state}" if venue.city and venue.state else venue.address,
                "capacity": venue.capacity,
                "amenities": venue.amenities,
                "categories": venue.categories,
                "rating": venue.rating
            })
        
        prompt = f"""
        Rank these venues by relevance to the query: "{query}"
        
        Venues: {json.dumps(venue_data, indent=2)}
        
        Return a JSON array of venue IDs in order of relevance (most relevant first):
        ["venue_id_1", "venue_id_2", ...]
        """
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "max_tokens": 1000
                },
                timeout=30.0
            )
            
            logger.info(f"OpenAI API response status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"OpenAI API response: {result}")
                content = result["choices"][0]["message"]["content"]
                try:
                    ranked_ids = json.loads(content)
                    logger.info(f"Parsed ranked venue IDs from OpenAI: {ranked_ids}")
                    venue_map = {venue.id: venue for venue in venues}
                    return [venue_map[venue_id] for venue_id in ranked_ids if venue_id in venue_map]
                except (json.JSONDecodeError, ValueError) as e:
                    logger.error(f"Error parsing OpenAI ranking response: {str(e)} | Content: {content}")
                    return venues
            else:
                logger.error(f"OpenAI API error during ranking: {response.status_code} - {response.text}")
                return venues
    
    async def _rank_with_anthropic(self, query: str, venues: List[Venue]) -> List[Venue]:
        logger.info(f"Calling Anthropic API to rank venues for query: '{query}'")
        venue_data = []
        for venue in venues:
            venue_data.append({
                "id": venue.id,
                "name": venue.name,
                "description": venue.description,
                "location": f"{venue.city}, {venue.state}" if venue.city and venue.state else venue.address,
                "capacity": venue.capacity,
                "amenities": venue.amenities,
                "categories": venue.categories,
                "rating": venue.rating
            })
        
        prompt = f"""
        Rank these venues by relevance to the query: "{query}"
        
        Venues: {json.dumps(venue_data, indent=2)}
        
        Return a JSON array of venue IDs in order of relevance (most relevant first):
        ["venue_id_1", "venue_id_2", ...]
        """
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.anthropic_api_key,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-3-sonnet-20240229",
                    "max_tokens": 1000,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=30.0
            )
            
            logger.info(f"Anthropic API response status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"Anthropic API response: {result}")
                content = result["content"][0]["text"]
                try:
                    ranked_ids = json.loads(content)
                    logger.info(f"Parsed ranked venue IDs from Anthropic: {ranked_ids}")
                    venue_map = {venue.id: venue for venue in venues}
                    return [venue_map[venue_id] for venue_id in ranked_ids if venue_id in venue_map]
                except (json.JSONDecodeError, ValueError) as e:
                    logger.error(f"Error parsing Anthropic ranking response: {str(e)} | Content: {content}")
                    return venues
            else:
                logger.error(f"Anthropic API error during ranking: {response.status_code} - {response.text}")
                return venues 