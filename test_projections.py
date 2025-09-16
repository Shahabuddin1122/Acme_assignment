#!/usr/bin/env python3
"""
Simple test script to verify the projection functionality works.
This script tests the backend API endpoints for projections.
"""

import requests
import json
import uuid

# Configuration
BASE_URL = "http://localhost:5000/api"
CAMERA_ID = "test-camera-id"  # Replace with actual camera ID for testing

def test_projection_endpoints():
    """Test the projection API endpoints"""
    
    print("Testing Projection API Endpoints")
    print("=" * 40)
    
    # Test 1: Get projections (should return empty list initially)
    print("\n1. Testing GET /camera/{camera_id}/projections")
    try:
        response = requests.get(f"{BASE_URL}/camera/{CAMERA_ID}/projections")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            projections = response.json()
            print(f"Projections: {len(projections)} found")
            print(f"Response: {json.dumps(projections, indent=2)}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 2: Create a new projection
    print("\n2. Testing POST /camera/{camera_id}/projections")
    try:
        projection_data = {
            "projection_name": "Test Projection 1",
            "copy_from_active": False
        }
        response = requests.post(
            f"{BASE_URL}/camera/{CAMERA_ID}/projections",
            json=projection_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 201:
            result = response.json()
            projection_id = result.get("projection_id")
            print(f"Created projection with ID: {projection_id}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 3: Create another projection
    print("\n3. Testing POST /camera/{camera_id}/projections (second projection)")
    try:
        projection_data = {
            "projection_name": "Test Projection 2",
            "copy_from_active": True
        }
        response = requests.post(
            f"{BASE_URL}/camera/{CAMERA_ID}/projections",
            json=projection_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 201:
            result = response.json()
            projection_id_2 = result.get("projection_id")
            print(f"Created second projection with ID: {projection_id_2}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 4: Get projections again (should now have 2 projections)
    print("\n4. Testing GET /camera/{camera_id}/projections (after creation)")
    try:
        response = requests.get(f"{BASE_URL}/camera/{CAMERA_ID}/projections")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            projections = response.json()
            print(f"Projections: {len(projections)} found")
            for proj in projections:
                print(f"  - {proj['projection_name']} (ID: {proj['projection_id']}, Active: {proj['is_active']})")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 5: Update undistortion parameters for a projection
    print("\n5. Testing PUT /camera/{camera_id}/projections/{projection_id}/undistortion")
    try:
        undistortion_data = {
            "x": 60,
            "y": 60,
            "w": 60,
            "h": 60,
            "k1": 0.1,
            "k2": 0.05,
            "p1": 0.01,
            "p2": 0.01,
            "k3": 0.001,
            "zoom": 1.0
        }
        # Use the first projection ID if available
        if 'projection_id' in locals():
            response = requests.put(
                f"{BASE_URL}/camera/{CAMERA_ID}/projections/{projection_id}/undistortion",
                json=undistortion_data,
                headers={"Content-Type": "application/json"}
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print("Undistortion parameters updated successfully")
            else:
                print(f"Error: {response.text}")
        else:
            print("No projection ID available for testing")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test 6: Update homography points for a projection
    print("\n6. Testing PUT /camera/{camera_id}/projections/{projection_id}/homography")
    try:
        homography_data = [
            {  # Source points
                "1": {"x": 0.1, "y": 0.1},
                "2": {"x": 0.9, "y": 0.1},
                "3": {"x": 0.9, "y": 0.9},
                "4": {"x": 0.1, "y": 0.9}
            },
            {  # Destination points
                "1": {"x": 0.1, "y": 0.1},
                "2": {"x": 0.9, "y": 0.1},
                "3": {"x": 0.9, "y": 0.9},
                "4": {"x": 0.1, "y": 0.9}
            }
        ]
        # Use the first projection ID if available
        if 'projection_id' in locals():
            response = requests.put(
                f"{BASE_URL}/camera/{CAMERA_ID}/projections/{projection_id}/homography",
                json=homography_data,
                headers={"Content-Type": "application/json"}
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print("Homography points updated successfully")
            else:
                print(f"Error: {response.text}")
        else:
            print("No projection ID available for testing")
    except Exception as e:
        print(f"Exception: {e}")
    
    print("\n" + "=" * 40)
    print("Test completed!")

if __name__ == "__main__":
    print("Projection API Test Script")
    print("Make sure the backend server is running on http://localhost:5000")
    print("Update CAMERA_ID variable with a valid camera ID for testing")
    print()
    
    # Uncomment the line below to run the tests
    # test_projection_endpoints()
    
    print("To run the tests, uncomment the test_projection_endpoints() call in the script")

