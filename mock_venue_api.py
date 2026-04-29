#!/usr/bin/env python3
"""
Mock Venue API for testing the Venue Search Service
"""

from fastapi import FastAPI, Query
from typing import List, Optional, Dict, Any
import random
from datetime import datetime, timedelta
import uvicorn

app = FastAPI(title="Mock Venue API", version="1.0.0")

# Mock venue data
MOCK_VENUES = [
    {
        "id": "venue_001",
        "name": "The Grand Ballroom",
        "description": "Elegant ballroom perfect for weddings and corporate events",
        "address": "123 Main Street",
        "city": "New York",
        "state": "NY",
        "country": "USA",
        "postal_code": "10001",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "phone": "+1-555-0123",
        "email": "info@grandballroom.com",
        "website": "https://grandballroom.com",
        "capacity": 300,
        "amenities": ["parking", "catering", "audio_visual", "dance_floor"],
        "categories": ["wedding", "corporate", "ballroom"],
        "price_range": "$$$",
        "rating": 4.8,
        "images": ["https://example.com/venue1.jpg"],
        "availability": {"available": True},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    },
    {
        "id": "venue_002",
        "name": "Riverside Garden",
        "description": "Beautiful outdoor garden venue with river views",
        "address": "456 River Road",
        "city": "Los Angeles",
        "state": "CA",
        "country": "USA",
        "postal_code": "90210",
        "latitude": 34.0522,
        "longitude": -118.2437,
        "phone": "+1-555-0456",
        "email": "events@riversidegarden.com",
        "website": "https://riversidegarden.com",
        "capacity": 150,
        "amenities": ["outdoor_seating", "garden", "parking", "catering"],
        "categories": ["wedding", "outdoor", "garden"],
        "price_range": "$$",
        "rating": 4.6,
        "images": ["https://example.com/venue2.jpg"],
        "availability": {"available": True},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    },
    {
        "id": "venue_003",
        "name": "Tech Conference Center",
        "description": "Modern conference center with state-of-the-art facilities",
        "address": "789 Innovation Drive",
        "city": "San Francisco",
        "state": "CA",
        "country": "USA",
        "postal_code": "94105",
        "latitude": 37.7749,
        "longitude": -122.4194,
        "phone": "+1-555-0789",
        "email": "bookings@techconference.com",
        "website": "https://techconference.com",
        "capacity": 500,
        "amenities": ["audio_visual", "wifi", "catering", "parking", "projector"],
        "categories": ["corporate", "conference", "tech"],
        "price_range": "$$$",
        "rating": 4.9,
        "images": ["https://example.com/venue3.jpg"],
        "availability": {"available": True},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    },
    {
        "id": "venue_004",
        "name": "Downtown Restaurant",
        "description": "Upscale restaurant with private dining rooms",
        "address": "321 Downtown Ave",
        "city": "Chicago",
        "state": "IL",
        "country": "USA",
        "postal_code": "60601",
        "latitude": 41.8781,
        "longitude": -87.6298,
        "phone": "+1-555-0321",
        "email": "reservations@downtownrestaurant.com",
        "website": "https://downtownrestaurant.com",
        "capacity": 80,
        "amenities": ["outdoor_seating", "private_rooms", "catering", "bar"],
        "categories": ["restaurant", "dining", "private_events"],
        "price_range": "$$",
        "rating": 4.5,
        "images": ["https://example.com/venue4.jpg"],
        "availability": {"available": True},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    },
    {
        "id": "venue_005",
        "name": "Live Music Bar",
        "description": "Intimate bar with live music and event space",
        "address": "654 Music Street",
        "city": "Austin",
        "state": "TX",
        "country": "USA",
        "postal_code": "73301",
        "latitude": 30.2672,
        "longitude": -97.7431,
        "phone": "+1-555-0654",
        "email": "events@livemusicbar.com",
        "website": "https://livemusicbar.com",
        "capacity": 120,
        "amenities": ["live_music", "bar", "dance_floor", "parking"],
        "categories": ["bar", "live_music", "entertainment"],
        "price_range": "$",
        "rating": 4.3,
        "images": ["https://example.com/venue5.jpg"],
        "availability": {"available": True},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
]

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Mock Venue API",
        "version": "1.0.0",
        "endpoints": {
            "venues": "/venues",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "mock-venue-api"}

@app.get("/venues")
async def get_venues(
    q: Optional[str] = Query(None, description="Search query"),
    location: Optional[str] = Query(None, description="Location filter"),
    capacity_min: Optional[int] = Query(None, description="Minimum capacity"),
    capacity_max: Optional[int] = Query(None, description="Maximum capacity"),
    price_range: Optional[str] = Query(None, description="Price range filter"),
    amenities: Optional[str] = Query(None, description="Comma-separated amenities"),
    categories: Optional[str] = Query(None, description="Comma-separated categories"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    sort_by: Optional[str] = Query("relevance", description="Sort field"),
    sort_order: str = Query("desc", description="Sort order")
):
    """Get venues with filtering and search"""
    
    # Start with all venues
    filtered_venues = MOCK_VENUES.copy()
    
    # Apply search query filter
    if q:
        query_lower = q.lower()
        filtered_venues = [
            venue for venue in filtered_venues
            if (query_lower in venue["name"].lower() or
                query_lower in venue["description"].lower() or
                query_lower in venue["city"].lower())
        ]
    
    # Apply location filter
    if location:
        location_lower = location.lower()
        filtered_venues = [
            venue for venue in filtered_venues
            if location_lower in venue["city"].lower() or location_lower in venue["state"].lower()
        ]
    
    # Apply capacity filters
    if capacity_min is not None:
        filtered_venues = [venue for venue in filtered_venues if venue["capacity"] >= capacity_min]
    
    if capacity_max is not None:
        filtered_venues = [venue for venue in filtered_venues if venue["capacity"] <= capacity_max]
    
    # Apply price range filter
    if price_range:
        filtered_venues = [venue for venue in filtered_venues if venue["price_range"] == price_range]
    
    # Apply amenities filter
    if amenities:
        required_amenities = [a.strip().lower() for a in amenities.split(",")]
        filtered_venues = [
            venue for venue in filtered_venues
            if all(amenity in [a.lower() for a in venue["amenities"]] for amenity in required_amenities)
        ]
    
    # Apply categories filter
    if categories:
        required_categories = [c.strip().lower() for c in categories.split(",")]
        filtered_venues = [
            venue for venue in filtered_venues
            if any(category in [cat.lower() for cat in venue["categories"]] for category in required_categories)
        ]
    
    # Apply sorting
    if sort_by == "rating":
        filtered_venues.sort(key=lambda x: x["rating"] or 0, reverse=(sort_order == "desc"))
    elif sort_by == "capacity":
        filtered_venues.sort(key=lambda x: x["capacity"] or 0, reverse=(sort_order == "desc"))
    elif sort_by == "name":
        filtered_venues.sort(key=lambda x: x["name"], reverse=(sort_order == "desc"))
    else:  # relevance - random for demo
        random.shuffle(filtered_venues)
    
    # Apply pagination
    total_count = len(filtered_venues)
    paginated_venues = filtered_venues[offset:offset + limit]
    
    return {
        "venues": paginated_venues,
        "total_count": total_count,
        "limit": limit,
        "offset": offset,
        "has_more": offset + limit < total_count
    }

@app.get("/venues/{venue_id}")
async def get_venue(venue_id: str):
    """Get a specific venue by ID"""
    for venue in MOCK_VENUES:
        if venue["id"] == venue_id:
            return venue
    
    return {"error": "Venue not found"}, 404

if __name__ == "__main__":
    uvicorn.run(
        "mock_venue_api:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    ) 