import jinja2
from workers import WorkerEntrypoint
from app import app

# Set up Jinja2 template engine
environment = jinja2.Environment()
template = environment.from_string("Hello, {{ name }}!")
# Make the template available to app.py
import app
app.template = template


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        import asgi

        # Make KV binding available to FastAPI app
        # The 1p_DB KV store is bound in wrangler.toml
        return await asgi.fetch(app, request.js_object, self.env)
