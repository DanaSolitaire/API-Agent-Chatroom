"""Process entrypoint. Uvicorn loads app from this module.

Wire-up
    Create one Settings, one RoomStore, and one ColabClient when the
    process starts. Hang them on app.state so routes can reach them.
    On shutdown, close the Colab HTTP client.
    Include the rooms router with the prefix /api.
    Title the API "API Agent Chatroom".

GET /health
    Return status "ok" and colab_configured.
    This check must not call Google Colab. It only reports whether a base
    URL is configured, so Docker can show the process is up before the
    notebook is running.
"""


from fastapi import FastAPI
from app.store import RoomStore
from app.cast import current_cast

"""
app = FastAPI()

@app.on_event("startup")
async def startup_event():
    app.state.store = RoomStore()
    app.state.cast = current_cast()

@app.on_event("shutdown")
"""


