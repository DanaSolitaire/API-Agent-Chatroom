"""Room, agent, and message routes. Mount this router at /api.

Helpers
    _store(request) reads the RoomStore saved on app.state at startup.
    _colab(request) reads the ColabClient saved there.

POST /rooms                     201 Room
    Body: RoomCreate. Create an empty room.

GET /rooms                      200 list of RoomSummary
    List rooms without transcripts.

GET /rooms/{room_id}            200 Room
    Return agents and the transcript. 404 when the room is missing.

DELETE /rooms/{room_id}         204
    Delete the room. 404 when it is missing.

POST /rooms/{room_id}/agents    201 Agent
    Body: AgentCreate. Take the room lock, then add the agent.
    404 when the room is missing. 409 when the room already has MAX_AGENTS
    agents.

DELETE /rooms/{room_id}/agents/{agent_id}    204
    Take the room lock, then remove the agent.
    404 when the room or the agent is missing.

POST /rooms/{room_id}/messages  200 Room
    Body: MessageCreate. Save the user line and collect one reply from
    each agent.
    404 when the room is missing.
    503 when COLAB_BASE_URL is unset.
    502 when the Colab endpoint fails.
    Replies already stored before a failure stay in the room.
"""
