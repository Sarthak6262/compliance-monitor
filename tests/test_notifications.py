from app.services.notification_service import NotificationService


def test_reminder_generation_and_deduplication(app):
    """Test generating compliance reminders and ensuring deduplication."""
    with app.app_context():
        # First run generates reminders
        result1 = NotificationService.generate_all_reminders()
        assert result1["total_generated"] >= 1

        # Second immediate run should generate 0 duplicates
        result2 = NotificationService.generate_all_reminders()
        assert result2["missing_reminders"] == 0
        assert result2["expired_reminders"] == 0


def test_notification_apis(client, hr_headers):
    """Test notification listing and mark as read."""
    # List notifications
    res = client.get("/api/notifications?employee_id=EMP101", headers=hr_headers)
    assert res.status_code == 200
    notifs = res.get_json()["data"]
    assert len(notifs) >= 1
    notif_id = notifs[0]["id"]

    # Mark as read
    read_res = client.put(f"/api/notifications/{notif_id}/read", headers=hr_headers)
    assert read_res.status_code == 200
    assert read_res.get_json()["data"]["status"] == "READ"
