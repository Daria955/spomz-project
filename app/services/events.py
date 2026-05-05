import json
from sqlalchemy.orm import Session
from app.models.event_outbox import EventOutbox
from app.worker import publish_domain_event


def add_domain_event(db: Session, event_name: str, payload: dict):
    db.add(EventOutbox(event_name=event_name, payload=json.dumps(payload, ensure_ascii=False), published=False))


def publish_pending_events(db: Session):
    events = db.query(EventOutbox).filter(EventOutbox.published == False).all()
    for event in events:
        publish_domain_event.delay(event.id, event.event_name, event.payload)
        event.published = True
    db.commit()
