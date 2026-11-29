"""Run room store steps and print what happened (for learning / smoke checks).

From the repo root:

    .\\.venv\\Scripts\\python.exe scripts\\demo_room_store.py
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.cast import current_cast
from app.store import RoomStore


def _show(label: str, obj: object) -> None:
    print(f"\n=== {label} ===")
    if hasattr(obj, "model_dump"):
        print(json.dumps(obj.model_dump(mode="json"), indent=2, default=str))
    elif isinstance(obj, list) and obj and hasattr(obj[0], "model_dump"):
        print(json.dumps([x.model_dump(mode="json") for x in obj], indent=2, default=str))
    else:
        print(obj)


async def main() -> None:
    store = RoomStore()

    room = await store.create_room("demo-lobby")
    _show("Created room", room)

    cast = current_cast().characters[:3]
    async with store.room_lock(room.id):
        live = store.get_live_room(room.id)
        for agent in cast:
            store.add_agent(live, agent.name, agent.persona)

    room = await store.get_room(room.id)
    _show("After adding agents", room.agents)

    async with store.room_lock(room.id):
        live = store.get_live_room(room.id)
        store.add_message(live, "dana", "user", "Anyone want coffee?")
        if live.agents:
            first = live.agents[0]
            store.add_message(
                live,
                first.name,
                "agent",
                "(fake reply for demo — Colab not called)",
                agent_id=first.id,
            )

    room = await store.get_room(room.id)
    _show("Transcript", room.messages)
    _show("Chat history helper", store.get_chat_history(room.id))
    _show("All rooms", await store.list_rooms())


if __name__ == "__main__":
    asyncio.run(main())