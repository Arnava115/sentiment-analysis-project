from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class SearchRequest(BaseModel):
    """Search request model"""
    query: str = Field(..., description="Natural language search query", min_length=1, max_length=500)
    filters: Optional[Dict[str, Any]] = Field(default=None, description="Additional search filters")
    limit: Optional[int] = Field(default=20, ge=1, le=100, description="Maximum number of results")
    offset: Optional[int] = Field(default=0, ge=0, description="Number of results to skip")

class Venue(BaseModel):
    """Venue model"""
    id: str = Field(..., description="Unique venue identifier")
    name: str = Field(..., description="Venue name")
    description: Optional[str] = Field(default=None, description="Venue description")
    address: Optional[str] = Field(default=None, description="Venue address")
    city: Optional[str] = Field(default=None, description="City")
    state: Optional[str] = Field(default=None, description="State")
    country: Optional[str] = Field(default=None, description="Country")
    postal_code: Optional[str] = Field(default=None, description="Postal code")
    latitude: Optional[float] = Field(default=None, description="Latitude coordinate")
    longitude: Optional[float] = Field(default=None, description="Longitude coordinate")
    phone: Optional[str] = Field(default=None, description="Contact phone number")
    email: Optional[str] = Field(default=None, description="Contact email")
    website: Optional[str] = Field(default=None, description="Website URL")
    capacity: Optional[int] = Field(default=None, description="Venue capacity")
    amenities: Optional[List[str]] = Field(default=None, description="Available amenities")
    categories: Optional[List[str]] = Field(default=None, description="Venue categories")
    price_range: Optional[str] = Field(default=None, description="Price range (e.g., $, $$, $$$)")
    rating: Optional[float] = Field(default=None, ge=0, le=5, description="Average rating")
    images: Optional[List[str]] = Field(default=None, description="Image URLs")
    availability: Optional[Dict[str, Any]] = Field(default=None, description="Availability information")
    created_at: Optional[datetime] = Field(default=None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(default=None, description="Last update timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SearchResponse(BaseModel):
    """Search response model"""
    query: str = Field(..., description="Original search query")
    venues: List[Venue] = Field(..., description="List of matching venues")
    total_count: int = Field(..., description="Total number of matching venues")
    enhanced_query: Optional[str] = Field(default=None, description="LLM-enhanced search query")
    search_time_ms: Optional[float] = Field(default=None, description="Search execution time in milliseconds")
    filters_applied: Optional[Dict[str, Any]] = Field(default=None, description="Filters that were applied")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class EnhancedSearchParams(BaseModel):
    """LLM-enhanced search parameters"""
    keywords: List[str] = Field(default_factory=list, description="Extracted keywords")
    location: Optional[str] = Field(default=None, description="Extracted location")
    capacity_min: Optional[int] = Field(default=None, description="Minimum capacity")
    capacity_max: Optional[int] = Field(default=None, description="Maximum capacity")
    price_range: Optional[str] = Field(default=None, description="Price range preference")
    amenities: List[str] = Field(default_factory=list, description="Required amenities")
    categories: List[str] = Field(default_factory=list, description="Venue categories")
    date_range: Optional[Dict[str, str]] = Field(default=None, description="Date range for availability")
    radius: Optional[float] = Field(default=None, description="Search radius in miles/km")
    sort_by: Optional[str] = Field(default=None, description="Sort criteria")
    sort_order: Optional[str] = Field(default="desc", description="Sort order (asc/desc)") 