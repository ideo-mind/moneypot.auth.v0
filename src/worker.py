from workers import WorkerEntrypoint
from app import app


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        import asgi

        # Make KV binding available to FastAPI app
        # The DB_1P KV store is bound in wrangler.toml
        return await asgi.fetch(app, request.js_object, self.env)
