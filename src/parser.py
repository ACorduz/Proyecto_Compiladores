import ast
from typing import List
from .models import Route
import os

VALID_DECORATORS = {"get", "post", "put", "delete", "patch", "options", "head"}

def _get_constant_str(node):
    # helper to get string value if AST node is Constant or Str
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Str):
        return node.s
    return None

def extract_routes_from_file(filepath: str) -> List[Route]:
    """
    Parse a Python file and extract FastAPI-like routes defined with decorators
    such as @app.get("/path") or @router.post("/path").
    """
    with open(filepath, "r", encoding="utf-8") as f:
        code = f.read()

    tree = ast.parse(code, filename=filepath)
    routes = []

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            func_args = [arg.arg for arg in node.args.args]
            for dec in node.decorator_list:
                # we want decorators that are calls like app.get("/x") or router.post("/x")
                if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
                    attr = dec.func
                    method_name = getattr(attr, "attr", None)
                    if method_name and method_name.lower() in VALID_DECORATORS:
                        # attempt to get first positional argument as path string
                        path_arg = dec.args[0] if dec.args else None
                        path = _get_constant_str(path_arg) or "UNKNOWN"
                        r = Route(
                            method=method_name.upper(),
                            path=path,
                            func_name=node.name,
                            file=os.path.abspath(filepath),
                            line=node.lineno,
                            func_args=func_args
                        )
                        routes.append(r)
    return routes


def extract_routes_from_path(path: str) -> List[Route]:
    """
    Recursively walk a directory and extract routes from all .py files.
    """
    all_routes = []
    for root, dirs, files in os.walk(path):
        for fname in files:
            if fname.endswith(".py"):
                fpath = os.path.join(root, fname)
                try:
                    rs = extract_routes_from_file(fpath)
                    all_routes.extend(rs)
                except SyntaxError as e:
                    # skip files that can't be parsed
                    print(f"Skipping {fpath}: SyntaxError {e}")
    return all_routes
