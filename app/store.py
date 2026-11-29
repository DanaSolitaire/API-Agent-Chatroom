"""In-memory rooms. This module is the only place that mutates room state.

Data
    A map of room id to Room, and a map of room id to an asyncio lock.
    A separate guard lock protects those two maps. Room data is not
    written to disk.

Copies versus the live object
    Reads that leave this module return a deep copy, so a caller cannot
    change stored state by editing the result. Mutations go through the
    live object while the caller holds that room's lock.

Exceptions
    RoomNotFound when a room id is missing.
    AgentNotFound when an agent id is missing from a room.

RoomStore.__init__
    Start with no rooms. Prepare the guard lock here.

create_room(name) -> Room
    Create an empty room with a new id and a UTC timestamp. Store it and
    give it a lock. Return a copy.

list_rooms() -> list[RoomSummary]
    Return id, name, agent count, message count, and created_at for every
    room. Do not include transcripts.

get_room(room_id) -> Room
    Return a copy of one room, or raise RoomNotFound.

delete_room(room_id)
    Wait until any in-progress turn on that room finishes, then remove the
    room and its lock. Raise RoomNotFound if it is already gone. Take the
    guard lock and the room lock in an order that cannot deadlock with a
    turn that already holds the room lock.

room_lock(room_id) -> lock
    Return the lock that serializes changes to one room. Raise RoomNotFound
    if the room does not exist. Callers use this around add, remove, and
    message posting.

get_live_room(room_id) -> Room
    Return the stored room itself so the caller can change it. Only call
    this while holding room_lock. Raise RoomNotFound if it is gone.

add_agent(room, name, persona) -> Agent
    Append an agent with a new id to a live room. The caller already holds
    the room lock. persona is the system prompt for later replies.

remove_agent(room, agent_id)
    Remove that agent from a live room. The caller already holds the room
    lock. Raise AgentNotFound if the id is not in the room.

add_message(room, author, role, content, agent_id=None) -> Message
    Append a transcript line with a new id and a UTC timestamp. The caller
    already holds the room lock. role is "user" or "agent". agent_id links
    an agent reply to the agent who wrote it.
"""

import asyncio
from datetime import UTC, datetime
from typing import Literal

from app.schemas import Agent, Message, Room, RoomSummary


class RoomNotFound(Exception):
    pass


class AgentNotFound(Exception):
    pass


class RoomStore:
    def __init__(self) -> None:
        self._rooms: dict[int, Room] = {}
        self._locks: dict[int, asyncio.Lock] = {}
        self._guard = asyncio.Lock()
        self._next_room_id = 1
        self._next_agent_id = 1
        self._next_message_id = 1
        self._chat_history: dict[int, list[Message]] = {}

    async def create_room(self, name: str) -> Room:
        room = Room(
            id=self._next_room_id,
            name=name,
            agents=[],
            messages=[],
            created_at=datetime.now(UTC),
        )
        self._next_room_id += 1
        async with self._guard:
            self._rooms[room.id] = room
            self._locks[room.id] = asyncio.Lock()
        return room.model_copy(deep=True)

    async def list_rooms(self) -> list[RoomSummary]:
        async with self._guard:
            rooms = list(self._rooms.values())
        return [
            RoomSummary(
                id=room.id,
                name=room.name,
                agent_count=len(room.agents),
                message_count=len(room.messages),
            )
            for room in rooms
        ]

    async def get_room(self, room_id: int) -> Room:
        async with self._guard:
            room = self._rooms.get(room_id)
        if room is None:
            raise RoomNotFound(room_id)
        return room.model_copy(deep=True)

    async def delete_room(self, room_id: int) -> None:
        async with self._guard:
            lock = self._locks.get(room_id)
            if lock is None:
                raise RoomNotFound(room_id)
        async with lock, self._guard:
            if room_id not in self._rooms:
                raise RoomNotFound(room_id)
            del self._rooms[room_id]
            del self._locks[room_id]

    def room_lock(self, room_id: int) -> asyncio.Lock:
        try:
            return self._locks[room_id]
        except KeyError as exc:
            raise RoomNotFound(room_id) from exc

    def get_live_room(self, room_id: int) -> Room:
        room = self._rooms.get(room_id)
        if room is None:
            raise RoomNotFound(room_id)
        return room

    def add_agent(self, room: Room, name: str, persona: str) -> Agent:
        agent = Agent(
            id=self._next_agent_id,
            name=name,
            persona=persona,
        )
        self._next_agent_id += 1
        room.agents.append(agent)
        return agent

    def remove_agent(self, room: Room, agent_id: int) -> None:
        remaining = [agent for agent in room.agents if agent.id != agent_id]
        if len(remaining) == len(room.agents):
            raise AgentNotFound(agent_id)
        room.agents = remaining

    def add_message(
        self,
        room: Room,
        author: str,
        role: Literal["user", "agent"],
        content: str,
        agent_id: int | None = None,
    ) -> Message:
        message = Message(
            id=self._next_message_id,
            author=author,
            role=role,
            content=content,
            agent_id=agent_id if agent_id is not None else -1,
            created_at=datetime.now(UTC),
        )
        self._next_message_id += 1
        room.messages.append(message)
        self._chat_history.setdefault(room.id, []).append(message)
        return message
    
    def get_chat_history(self, room_id: int) -> list[Message]:
        return self._chat_history.get(room_id, [])
        