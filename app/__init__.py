"""Multi-agent chatroom API.

Architecture
------------
This process is the chatroom. It does not load model weights. A notebook
running in Google Colab serves the model and exposes an OpenAI-compatible
endpoint. Docker runs only this API.

    client
      |  HTTP /api/...
      v
    app/main.py          process startup, /health
      |
      v
    app/api/rooms.py     translate HTTP into store and chat calls
      |                \
      v                 v
    app/chat.py      app/store.py     turn order        in-memory rooms
      |
      v
    app/colab.py         POST {COLAB_BASE_URL}/v1/chat/completions
      |
      v
    Google Colab

One user message is one turn. Agents who already joined the room reply in
join order. Each later agent sees replies posted earlier in that same turn.
Rooms live in memory and disappear when the process stops. A room holds at
most 8 agents. Prompts include only the latest 30 messages.

Suggested build order: schemas, config, store, colab, chat, routes, main.
"""
