"""Quick checks for room data (backs app/api/rooms.py once routes exist).

Run:
    .\\.venv\\Scripts\\python.exe -m unittest tests.test_room_store -v
"""

import unittest

from app.store import AgentNotFound, RoomNotFound, RoomStore


class RoomStoreTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.store = RoomStore()

    async def test_create_get_list(self) -> None:
        room = await self.store.create_room("lobby")
        self.assertEqual(room.name, "lobby")
        self.assertEqual(room.agents, [])
        self.assertEqual(room.messages, [])

        same = await self.store.get_room(room.id)
        self.assertEqual(same.id, room.id)
        self.assertEqual(same.name, "lobby")

        summaries = await self.store.list_rooms()
        self.assertEqual(len(summaries), 1)
        self.assertEqual(summaries[0].agent_count, 0)
        self.assertEqual(summaries[0].message_count, 0)

    async def test_copy_from_get_does_not_mutate_store(self) -> None:
        from datetime import UTC, datetime

        from app.schemas import Message

        room = await self.store.create_room("x")
        copy = await self.store.get_room(room.id)
        copy.messages.append(
            Message(
                id=999,
                author="hacker",
                role="user",
                content="nope",
                agent_id=-1,
                created_at=datetime.now(UTC),
            )
        )
        stored = await self.store.get_room(room.id)
        self.assertEqual(len(stored.messages), 0)

    async def test_agent_and_message_under_lock(self) -> None:
        room = await self.store.create_room("chat")
        async with self.store.room_lock(room.id):
            live = self.store.get_live_room(room.id)
            agent = self.store.add_agent(live, "Troll", "cause chaos")
            self.store.add_message(live, "jason", "user", "hello")
            self.store.add_message(
                live,
                agent.name,
                "agent",
                "reply",
                agent_id=agent.id,
            )

        updated = await self.store.get_room(room.id)
        self.assertEqual(len(updated.agents), 1)
        self.assertEqual(updated.agents[0].name, "Troll")
        self.assertEqual(len(updated.messages), 2)
        self.assertEqual(updated.messages[1].agent_id, agent.id)

    async def test_remove_agent(self) -> None:
        room = await self.store.create_room("r")
        async with self.store.room_lock(room.id):
            live = self.store.get_live_room(room.id)
            agent = self.store.add_agent(live, "A", "p")
            aid = agent.id
        async with self.store.room_lock(room.id):
            self.store.remove_agent(self.store.get_live_room(room.id), aid)
        with self.assertRaises(AgentNotFound):
            async with self.store.room_lock(room.id):
                self.store.remove_agent(
                    self.store.get_live_room(room.id),
                    aid,
                )

    async def test_delete_room(self) -> None:
        room = await self.store.create_room("gone")
        rid = room.id
        await self.store.delete_room(rid)
        with self.assertRaises(RoomNotFound):
            await self.store.get_room(rid)

    async def test_not_found(self) -> None:
        with self.assertRaises(RoomNotFound):
            await self.store.get_room(404)
        with self.assertRaises(RoomNotFound):
            self.store.room_lock(404)

    async def test_chat_history(self) -> None:
        room = await self.store.create_room("hist")
        async with self.store.room_lock(room.id):
            live = self.store.get_live_room(room.id)
            self.store.add_message(live, "u", "user", "one")
        history = self.store.get_chat_history(room.id)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].content, "one")

if __name__ == "__main__":
    unittest.main()