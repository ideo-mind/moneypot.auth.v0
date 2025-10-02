import requests
import pytest
import json
from conftest import REPO_ROOT


def test_money_pot_verifier(dev_server):
    port = dev_server
    base_url = f"http://localhost:{port}"

    # Test the root endpoint
    response = requests.get(f"{base_url}/")
    assert response.status_code == 200
    assert "Money Pot Verifier API" in response.text
    assert response.headers["content-type"] == "application/json"

    # Test the status endpoint
    response = requests.get(f"{base_url}/status")
    assert response.status_code == 200
    assert response.json()["status"] == "operational"
    assert response.json()["service"] == "money-pot-verifier"

    # Test registering a pot ID
    register_payload = {"pot_id": 42}
    response = requests.post(
        f"{base_url}/register",
        headers={"Content-Type": "application/json"},
        data=json.dumps(register_payload)
    )
    assert response.status_code == 200
    register_data = response.json()
    assert register_data["pot_id"] == 42
    assert len(register_data["character"]) == 1  # Should be a single character
    assert register_data["success"] is True

    # Store the assigned character for later verification
    assigned_character = register_data["character"]

    # Calculate the expected character (for our implementation)
    expected_character = chr(ord('A') + (42 % 26))  # Should be 'Q'
    assert assigned_character == expected_character

    # Test registering the same pot ID again (should return the same character)
    response = requests.post(
        f"{base_url}/register",
        headers={"Content-Type": "application/json"},
        data=json.dumps(register_payload)
    )
    assert response.status_code == 200
    register_data = response.json()
    assert register_data["character"] == assigned_character

    # Test verifying with the correct character
    verify_payload = {"pot_id": 42, "character": assigned_character}
    response = requests.post(
        f"{base_url}/verify",
        headers={"Content-Type": "application/json"},
        data=json.dumps(verify_payload)
    )
    assert response.status_code == 200
    verify_data = response.json()
    assert verify_data["pot_id"] == 42
    assert verify_data["valid"] is True

    # Test verifying with an incorrect character
    incorrect_char = chr(ord(assigned_character) + 1)  # Get a different character
    verify_payload = {"pot_id": 42, "character": incorrect_char}
    response = requests.post(
        f"{base_url}/verify",
        headers={"Content-Type": "application/json"},
        data=json.dumps(verify_payload)
    )
    assert response.status_code == 200
    verify_data = response.json()
    assert verify_data["pot_id"] == 42
    assert verify_data["valid"] is False

    # Test verifying a non-existent pot ID
    verify_payload = {"pot_id": 999, "character": "X"}
    response = requests.post(
        f"{base_url}/verify",
        headers={"Content-Type": "application/json"},
        data=json.dumps(verify_payload)
    )
    assert response.status_code == 200
    verify_data = response.json()
    assert verify_data["pot_id"] == 999
    assert verify_data["valid"] is False
    assert verify_data["message"] == "Pot ID not found"
