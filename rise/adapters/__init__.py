"""One adapter per source-data layout. Each returns a rise.common.Bundle."""
import importlib


def run_adapter(name: str, project_id: str, code: str, pname: str, folder):
    mod = importlib.import_module(f"rise.adapters.{name}")
    return mod.build(project_id=project_id, code=code, name=pname, folder=folder)
