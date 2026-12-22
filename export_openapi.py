import json
from src.api.main import app
from fastapi.openapi.utils import get_openapi
import os

os.makedirs('docs', exist_ok=True)
openapi_schema = get_openapi(
    title=app.title,
    version=app.version,
    openapi_version=app.openapi_version,
    description=app.description,
    routes=app.routes,
)
with open("docs/openapi.json", "w") as f:
    json.dump(openapi_schema, f, indent=2)

print("OpenAPI spec exported to docs/openapi.json")
