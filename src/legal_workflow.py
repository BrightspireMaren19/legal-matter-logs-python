"""Matter intake, signed delivery, and deadline follow-up for an agent run."""
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from infrai_client import InfraiClient


@dataclass(frozen=True)
class Matter:
    matter_id: str
    client_name: str
    deadline: str
    signed_document_id: str


def ship_matter(matter: Matter, client: InfraiClient) -> list[dict[str, Any]]:
    """Emit the three state transitions an orchestration agent can search later."""
    events = [
        {"event_id": str(uuid4()), "event": "matter_intake", "matter_id": matter.matter_id,
         "client_name": matter.client_name, "deadline": matter.deadline},
        {"event_id": str(uuid4()), "event": "signed_document_delivery", "matter_id": matter.matter_id,
         "signed_document_id": matter.signed_document_id},
        {"event_id": str(uuid4()), "event": "deadline_follow_up", "matter_id": matter.matter_id,
         "deadline": matter.deadline, "status": "queued"},
    ]
    for event in events:
        event["level"] = "info"
        event["message"] = f"{event['event']} for matter {matter.matter_id}"
        client.ingest(event)
    return events


def find_matter(matter_id: str, client: InfraiClient) -> dict[str, Any]:
    return client.search(matter_id)


if __name__ == "__main__":
    matter = Matter("MAT-1042", "Northwind Legal", "2026-11-15", "DOC-88")
    api = InfraiClient()
    ship_matter(matter, api)
    print(find_matter(matter.matter_id, api))
    print(api.account_keys())

