"""
Request and response shapes. No behavior lives here.

Define these models when you implement the API. Suggested limits: agent
name 1-64 characters, persona 1-4000, room name 1-80, message author 1-64,
message content 1-8000. Message author defaults to "user".

AgentCreate
    Incoming body for adding an agent. Fields: name, persona.

Agent
    Stored agent. Fields: id, name, persona.
    persona is the system prompt used when this agent speaks.

MessageCreate
    Incoming body for a user turn. Fields: author, content.

Message
    One transcript line. Fields: id, author, role, content, agent_id,
    created_at.
    role is "user" or "agent". agent_id is set only on agent replies so a
    line can be tied back to the speaker.

RoomCreate
    Incoming body for creating a room. Fields: name.

Room
    Full room snapshot. Fields: id, name, agents, messages, created_at.

RoomSummary
    List item without the transcript. Fields: id, name, agent_count,
    message_count, created_at.
"""

from datetime import datetime

from pydantic import BaseModel, Field

class MessageCreate(BaseModel):
    author: str = Field(max_length=64)
    content: str = Field(max_length=8000)

class Message(BaseModel):
    id: int
    author: str = Field(max_length=64)
    role: str = Field(max_length=64)
    content: str = Field(max_length=8000)
    agent_id: int = Field(default=0)
    created_at: datetime = Field(default=datetime.now())

class AgentCreate(BaseModel):
    name: str = Field(max_length=64)
    persona: str = Field(max_length=4000)

class Agent(BaseModel):
    id: int
    name: str = Field(max_length=64)
    persona: str = Field(max_length=4000)
    chat_history: list[Message] = Field(default=[])

class RoomCreate(BaseModel):
    name: str = Field(max_length=80)

class Room(BaseModel):
    id: int
    name: str = Field(max_length=80)
    agents: list[Agent] = Field(default=[])
    messages: list[Message] = Field(default=[])
    created_at: datetime = Field(default=datetime.now())

class RoomSummary(BaseModel):
    id: int
    name: str = Field(max_length=80)
    agent_count: int = Field(default=0)
    message_count: int = Field(default=0)