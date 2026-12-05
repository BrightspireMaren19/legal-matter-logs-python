from legal_workflow import Matter, ship_matter


class RecordingClient:
    def __init__(self):
        self.events = []

    def ingest(self, event):
        self.events.append(event)
        return {"accepted": True}


def test_matter_is_emitted_in_follow_up_order():
    client = RecordingClient()
    matter = Matter("MAT-7", "Acme", "2026-12-01", "DOC-9")

    emitted = ship_matter(matter, client)

    assert [event["event"] for event in emitted] == [
        "matter_intake", "signed_document_delivery", "deadline_follow_up"
    ]
    assert client.events[-1]["status"] == "queued"
    assert all(event["matter_id"] == "MAT-7" for event in client.events)
    assert all(event["message"].strip() for event in client.events)

