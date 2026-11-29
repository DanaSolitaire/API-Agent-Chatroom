"""One user turn: save the human line, then ask each agent to speak.

Constants
    HISTORY_LIMIT = 30. Prompts include only the latest messages.
    MAX_AGENTS = 5. The route that adds agents enforces this.

transcript(room, agent) -> list of {role, content}
    Build the prompt for a single agent.
    First message is a system prompt: the agent name, the persona, and an
    instruction to write only that agent's next line.
    Then walk the recent history. Lines from this agent are assistant
    messages. Every other line is a user message prefixed with the
    speaker's name, so the model can tell participants apart.

post_message(store, colab, room_id, author, content) -> Room
    Hold the room lock for the whole turn so another request cannot
    interleave.
    Save the user message first.
    For each agent, in join order, build a transcript from the room as it
    stands now, call the Colab client, and save that reply before moving
    on. That is how later agents see earlier replies from this turn.
    Store an empty model reply as "...".
    Return a copy of the room after every agent has spoken.
    If the room has no agents, the user line is the only new message.
"""

from app.schemas import Room, Agent

def transcript(room:Room, agent:Agent) -> list[dict]:
    messages = []
    messages.append({"role": "system", "content": f"{agent.name}: {agent.persona}"})
    