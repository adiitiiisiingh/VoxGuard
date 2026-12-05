
from collections import defaultdict
from threading import RLock

from voxguard.ingestion.schemas import CallEvent, CallRecord


class CallProcessor:

    def __init__(self):
        self.calls = {}
        self.event_ids = set()
        self.lock = RLock()

    def ingest_event(self, event: CallEvent):

        with self.lock:

            if event.event_id in self.event_ids:
                return {
                    "status": "duplicate",
                    "event_id": event.event_id
                }

            if event.call_id not in self.calls:
                self.calls[event.call_id] = []

            self.calls[event.call_id].append(event)
            self.event_ids.add(event.event_id)

            return {
                "status": "accepted",
                "event_id": event.event_id,
                "call_id": event.call_id
            }

    def get_call_events(self, call_id: str):

        with self.lock:
            return self.calls.get(call_id, []).copy()

    def get_all_events(self):

        with self.lock:
            return [
                event
                for events in self.calls.values()
                for event in events
            ]

    def get_statistics(self):

        with self.lock:
            return {
                "total_calls": len(self.calls),
                "total_events": len(self.event_ids)
            }
