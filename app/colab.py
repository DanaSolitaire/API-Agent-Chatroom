"""HTTP client for the model hosted on Google Colab.

The notebook owns the weights. This client only speaks HTTP. The contract
is one POST to {COLAB_BASE_URL}/v1/chat/completions with a JSON body of
model, messages, and temperature. The reply text is
choices[0].message.content. Send the API key as a bearer token when one
is configured.

The API must still boot when COLAB_BASE_URL is empty. Fail only when a
turn actually needs a reply.

Exceptions
    ColabNotConfigured when the base URL is empty.
    ColabError when the request fails, times out, or the JSON is not a
    chat completion. Keep upstream error text short.

ColabClient.__init__(settings)
    Keep a stripped base URL, the model name, and one async HTTP client
    using the configured timeout. An empty URL is allowed.

configured
    True when a base URL is set. /health reads this and does not call Colab.

aclose
    Close the HTTP client during application shutdown.

chat(messages) -> str
    Post the messages and return the assistant text with surrounding
    whitespace removed. Raise ColabNotConfigured or ColabError as above.
"""
