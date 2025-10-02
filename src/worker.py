import jinja2
from workers import WorkerEntrypoint
from app import app

environment = jinja2.Environment()
template = environment.from_string("Hello, {{ name }}!")


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        import asgi

        return await asgi.fetch(app, request.js_object, self.env)
