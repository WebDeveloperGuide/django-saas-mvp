from importlib import import_module
import os

settings_module = os.environ.get("DJANGO_SETTINGS_MODULE")
if not settings_module:
    raise RuntimeError("DJANGO_SETTINGS_MODULE must be set to a settings module.")

try:
    config = import_module(settings_module)
except ImportError as exc:
    raise ImportError(
        f"Could not import settings module {settings_module}."
    ) from exc

for attr in dir(config):
    if attr.isupper():
        globals()[attr] = getattr(config, attr)
