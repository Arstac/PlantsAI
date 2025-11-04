import pytest
from fastapi import status


def test_create_plant(client, auth_headers):
    """Test creating a plant"""
    response = client.post(
        "/api/plants/",
        headers=auth_headers,
        json={
            "name": "My Monstera",
            "species": "Monstera deliciosa",
            "notes": "Located in living room"
        }
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "My Monstera"
    assert data["species"] == "Monstera deliciosa"
    assert "id" in data


def test_create_plant_unauthorized(client):
    """Test creating a plant without authentication"""
    response = client.post(
        "/api/plants/",
        json={"name": "My Plant", "species": "Some species"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_list_plants(client, auth_headers):
    """Test listing plants"""
    # Create some plants first
    client.post(
        "/api/plants/",
        headers=auth_headers,
        json={"name": "Plant 1", "species": "Species 1"}
    )
    client.post(
        "/api/plants/",
        headers=auth_headers,
        json={"name": "Plant 2", "species": "Species 2"}
    )

    response = client.get("/api/plants/", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "Plant 1"
    assert data[1]["name"] == "Plant 2"


def test_get_plant(client, auth_headers):
    """Test getting a specific plant"""
    # Create a plant
    create_response = client.post(
        "/api/plants/",
        headers=auth_headers,
        json={"name": "Test Plant", "species": "Test Species"}
    )
    plant_id = create_response.json()["id"]

    # Get the plant
    response = client.get(f"/api/plants/{plant_id}", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == plant_id
    assert data["name"] == "Test Plant"


def test_get_nonexistent_plant(client, auth_headers):
    """Test getting a plant that doesn't exist"""
    response = client.get("/api/plants/99999", headers=auth_headers)

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_update_plant(client, auth_headers):
    """Test updating a plant"""
    # Create a plant
    create_response = client.post(
        "/api/plants/",
        headers=auth_headers,
        json={"name": "Original Name", "species": "Original Species"}
    )
    plant_id = create_response.json()["id"]

    # Update the plant
    response = client.put(
        f"/api/plants/{plant_id}",
        headers=auth_headers,
        json={"name": "Updated Name", "notes": "Updated notes"}
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["notes"] == "Updated notes"
    assert data["species"] == "Original Species"  # Should remain unchanged


def test_delete_plant(client, auth_headers):
    """Test deleting a plant"""
    # Create a plant
    create_response = client.post(
        "/api/plants/",
        headers=auth_headers,
        json={"name": "Plant to Delete", "species": "Delete Species"}
    )
    plant_id = create_response.json()["id"]

    # Delete the plant
    response = client.delete(f"/api/plants/{plant_id}", headers=auth_headers)

    assert response.status_code == status.HTTP_204_NO_CONTENT

    # Verify it's deleted
    get_response = client.get(f"/api/plants/{plant_id}", headers=auth_headers)
    assert get_response.status_code == status.HTTP_404_NOT_FOUND
