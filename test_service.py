#!/usr/bin/env python3
"""
Test script for the Venue Search Service
"""

import asyncio
import httpx
import json
from datetime import datetime

# Test configuration
BASE_URL = "http://localhost:8000"

async def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        print(f"Health check status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")

async def test_root_endpoint():
    """Test the root endpoint"""
    print("\nTesting root endpoint...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/")
        print(f"Root endpoint status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")

async def test_search_endpoint():
    """Test the search endpoint"""
    print("\nTesting search endpoint...")
    
    # Test search request
    search_request = {
        "query": "Find a wedding venue in New York with capacity for 200 people",
        "limit": 5,
        "offset": 0
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/search",
            json=search_request,
            timeout=30.0
        )
        print(f"Search endpoint status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Query: {result.get('query')}")
            print(f"Total venues found: {result.get('total_count')}")
            print(f"Venues returned: {len(result.get('venues', []))}")
            
            # Print first venue details if available
            venues = result.get('venues', [])
            if venues:
                first_venue = venues[0]
                print(f"\nFirst venue:")
                print(f"  ID: {first_venue.get('id')}")
                print(f"  Name: {first_venue.get('name')}")
                print(f"  Location: {first_venue.get('city')}, {first_venue.get('state')}")
                print(f"  Capacity: {first_venue.get('capacity')}")
        else:
            print(f"Error: {response.text}")

async def test_different_search_queries():
    """Test different types of search queries"""
    print("\nTesting different search queries...")
    
    test_queries = [
        "Restaurant in San Francisco with outdoor seating",
        "Conference center for 500 people in Chicago",
        "Wedding venue with garden in Los Angeles",
        "Bar with live music in Austin",
        "Hotel ballroom for corporate event"
    ]
    
    async with httpx.AsyncClient() as client:
        for i, query in enumerate(test_queries, 1):
            print(f"\nQuery {i}: {query}")
            search_request = {
                "query": query,
                "limit": 3,
                "offset": 0
            }
            
            try:
                response = await client.post(
                    f"{BASE_URL}/search",
                    json=search_request,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"  Status: {response.status_code}")
                    print(f"  Venues found: {result.get('total_count')}")
                else:
                    print(f"  Status: {response.status_code}")
                    print(f"  Error: {response.text}")
                    
            except Exception as e:
                print(f"  Error: {str(e)}")

async def main():
    """Run all tests"""
    print("Starting Venue Search Service Tests")
    print("=" * 50)
    
    try:
        await test_health_check()
        await test_root_endpoint()
        await test_search_endpoint()
        await test_different_search_queries()
        
    except httpx.ConnectError:
        print("Error: Could not connect to the service. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Tests completed")

if __name__ == "__main__":
    asyncio.run(main()) 