#!/usr/bin/env python3
"""
Test script to verify the venue API integration
"""

import asyncio
import httpx
from app.services.venue_service import VenueService
from app.models.search import EnhancedSearchParams

async def test_venue_api():
    """Test the venue API integration"""
    print("Testing Venue API Integration")
    print("=" * 50)
    
    # Test direct API call
    print("1. Testing direct API call...")
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://api.livevibecheck.in/api/establishments",
            params={"lat": 13.070813156075628, "lng": 77.59725489806418}
        )
        print(f"API Response Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Found {len(data)} venues in API response")
            if data:
                first_venue = data[0]
                print(f"First venue: {first_venue.get('name', 'N/A')} - {first_venue.get('type', 'N/A')}")
                print(f"  Featured Tag: {first_venue.get('featuredTag', 'N/A')}")
                print(f"  Tags: {first_venue.get('tags', [])}")
                print(f"  Drinks: {[drink.get('name') for drink in first_venue.get('cards', {}).get('drinks', []) if drink.get('available')]}")
                print(f"  Offers: {[offer.get('name') for offer in first_venue.get('offers', []) if offer.get('name')]}")
        else:
            print(f"API Error: {response.text}")
    
    print("\n2. Testing VenueService...")
    service = VenueService("https://api.livevibecheck.in/api/establishments", None)
    
    # Test with search parameters
    params = EnhancedSearchParams(
        keywords=["restaurant"],
        location="Bengaluru"
    )
    
    venues = await service.search_venues(params, limit=5)
    print(f"Found {len(venues)} venues through VenueService")
    
    for i, venue in enumerate(venues[:3], 1):
        print(f"\n{i}. {venue.name}")
        print(f"   Description: {venue.description}")
        print(f"   Categories: {venue.categories}")
        print(f"   Address: {venue.address}")
        print(f"   Rating: {venue.rating}")
        print(f"   Amenities: {venue.amenities}")
        print(f"   Availability: {venue.availability}")
        print()

if __name__ == "__main__":
    asyncio.run(test_venue_api()) 