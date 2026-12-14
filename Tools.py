import json
from database import DatabaseManager


class ChatbotTools:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def list_gaming_events(self, city: str = "") -> str:
        events = self.db.get_events_by_city(city)
        if not events:
            return json.dumps({
                "message": f"No gaming events found for '{city}'. Try searching 'Laval' or 'Montreal'."
            })
        return json.dumps(events)

    def book_meetup_spot(self, event_id: str, user_name: str, party_size: int = 1) -> str:
        result = self.db.create_booking(event_id, user_name, party_size)
        return json.dumps(result)

    def execute_tool(self, func_name: str, func_args: dict) -> str:
        if func_name == "list_gaming_events":
            return self.list_gaming_events(city=func_args.get("city", ""))
        elif func_name == "book_meetup_spot":
            return self.book_meetup_spot(
                event_id=func_args.get("event_id", ""),
                user_name=func_args.get("user_name", "Guest"),
                party_size=int(func_args.get("party_size", 1)),
            )
        return json.dumps({"error": f"Unknown function: {func_name}"})

    @staticmethod
    def get_tools_schema() -> list[dict]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "list_gaming_events",
                    "description": "Lists gaming social events in a specific city (e.g., Laval, Montreal) or all local events if city is omitted.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {
                                "type": "string",
                                "description": "The city to search (e.g., 'Laval' or 'Montreal'). Leave empty to list all nearby events.",
                            }
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "book_meetup_spot",
                    "description": "Books a place to meet up at a specific gaming social event.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "event_id": {
                                "type": "string",
                                "description": "The exact event ID from the database (e.g., 'evt_lav_01').",
                            },
                            "user_name": {
                                "type": "string",
                                "description": "The name or gamertag of the user booking.",
                            },
                            "party_size": {
                                "type": "integer",
                                "description": "Number of people attending (default 1).",
                            },
                        },
                        "required": ["event_id", "user_name"],
                    },
                },
            },
        ]
