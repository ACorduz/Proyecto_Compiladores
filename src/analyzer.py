from typing import List, Tuple, Dict
from .models import Route
import re

_PARAM_RE = re.compile(r"{\s*([^/}]+)\s*}")  # matches {param}

def find_duplicates(routes: List[Route]) -> List[Route]:
    seen = set()
    duplicates = []
    for r in routes:
        key = r.key()
        if key in seen:
            duplicates.append(r)
        else:
            seen.add(key)
    return duplicates

def extract_path_params(path: str) -> List[str]:
    return _PARAM_RE.findall(path)

def is_param_path(path: str) -> bool:
    return bool(extract_path_params(path))

def find_shadowing(routes: List[Route]) -> List[Tuple[Route, Route]]:
    """
    Find potential shadowing: when a parameterized path like /x/{id} may
    shadow a static sibling /x/me (if both exist).
    We'll detect pairs where their static parts match and one has params.
    """
    by_prefix: Dict[str, List[Route]] = {}
    for r in routes:
        prefix = r.path.split("/", 2)[:2]  # crude prefix: ['', 'users'] -> '/users'
        # compute top-level prefix
        parts = r.path.strip("/").split("/")
        top = parts[0] if parts and parts[0] else ""
        by_prefix.setdefault(top, []).append(r)

    conflicts = []
    for top, group in by_prefix.items():
        statics = [r for r in group if not is_param_path(r.path)]
        params = [r for r in group if is_param_path(r.path)]
        # if static and param siblings exist, flag possible shadowing
        for s in statics:
            for p in params:
                # same HTTP method (shadowing relevant per method)
                if s.method == p.method:
                    # if param route would match anything in that position it can shadow
                    conflicts.append((p, s))  # param route shadows static route
    return conflicts

def find_unused_params(routes: List[Route]) -> List[Tuple[Route, str]]:
    unused = []
    for r in routes:
        params = extract_path_params(r.path)
        for p in params:
            # simple check: parameter must appear as function arg (FastAPI binds path params to fn args)
            if p not in r.func_args:
                unused.append((r, p))
            else:
                # further: check if arg appears in function body would require AST deeper analysis.
                # For speed in 2 days project we only check presence in signature (common case).
                pass
    return unused

def find_inaccessible_routes(routes: List[Route]) -> List[Route]:
    """
    Very simple heuristic: if same method/path exists under a prefix router and also top-level,
    we may flag possible inaccessible routes (due to include_router collisions).
    We'll detect if same path exists with different files but same method.
    """
    path_map = {}
    inaccessible = []
    for r in routes:
        key = (r.method, r.path)
        if key in path_map:
            # if defined in different file, flag as potential collision/inaccessibility
            prev = path_map[key]
            if prev.file != r.file:
                inaccessible.append(r)
        else:
            path_map[key] = r
    return inaccessible
