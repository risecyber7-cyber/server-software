from unittest.mock import patch


def auth_headers(client):
    register = client.post(
        "/api/v1/auth/register",
        json={"email": "scanuser@example.com", "password": "SecurePass123"},
    )
    token = register.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@patch("app.endpoints.targets.verify_target_ownership")
def test_target_create_verify_and_scan_queue(mock_verify, client):
    headers = auth_headers(client)

    target_resp = client.post("/api/v1/targets", json={"domain": "example.com"}, headers=headers)
    assert target_resp.status_code == 200
    target = target_resp.json()

    mock_verify.return_value = (True, "Domain verified")
    verify_resp = client.post(f"/api/v1/targets/{target['id']}/verify", headers=headers)
    assert verify_resp.status_code == 200
    assert verify_resp.json()["verified"] is True

    with patch("app.endpoints.scans.require_verified_target"):
        with patch("app.core.celery_client.celery_client.send_task") as send_task:
            scan_resp = client.post("/api/v1/scans", json={"target_id": target["id"]}, headers=headers)
            assert scan_resp.status_code == 200
            assert scan_resp.json()["status"] == "queued"
            send_task.assert_called_once()
