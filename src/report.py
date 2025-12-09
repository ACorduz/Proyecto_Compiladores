from typing import List, Tuple
from .models import Route
import json


def write_report_text(filename: str, routes: List[Route], duplicates: List[Route], 
                      shadowing: List[Tuple[Route, Route]], unused_params: List[Tuple[Route, str]], 
                      inaccessible: List[Route]):
    """
    Write a human-readable text report of route analysis results.
    """
    with open(filename, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("ROUTER GRAPH ANALYSIS REPORT\n")
        f.write("=" * 80 + "\n\n")
        
        # Summary
        f.write(f"Total Routes Found: {len(routes)}\n")
        f.write(f"Duplicates: {len(duplicates)}\n")
        f.write(f"Shadowing Issues: {len(shadowing)}\n")
        f.write(f"Unused Parameters: {len(unused_params)}\n")
        f.write(f"Inaccessible Routes: {len(inaccessible)}\n")
        f.write("\n" + "=" * 80 + "\n\n")
        
        # All Routes
        f.write("ALL ROUTES:\n")
        f.write("-" * 80 + "\n")
        for r in routes:
            f.write(f"{r.method:6s} {r.path:30s} -> {r.func_name}() at {r.file}:{r.line}\n")
        f.write("\n")
        
        # Duplicates
        if duplicates:
            f.write("DUPLICATE ROUTES:\n")
            f.write("-" * 80 + "\n")
            f.write("These routes have the same METHOD + PATH combination:\n\n")
            for r in duplicates:
                f.write(f"  {r.method} {r.path}\n")
                f.write(f"    in {r.file}:{r.line} ({r.func_name})\n")
            f.write("\n")
        
        # Shadowing
        if shadowing:
            f.write("SHADOWING ISSUES:\n")
            f.write("-" * 80 + "\n")
            f.write("Parameterized routes that may shadow static routes:\n\n")
            for param_route, static_route in shadowing:
                f.write(f"  {param_route.method} {param_route.path} (at {param_route.file}:{param_route.line})\n")
                f.write(f"    may shadow\n")
                f.write(f"  {static_route.method} {static_route.path} (at {static_route.file}:{static_route.line})\n\n")
        
        # Unused Parameters
        if unused_params:
            f.write("UNUSED PARAMETERS:\n")
            f.write("-" * 80 + "\n")
            f.write("Path parameters not found in function signature:\n\n")
            for route, param in unused_params:
                f.write(f"  {route.method} {route.path}\n")
                f.write(f"    parameter '{param}' not in function args: {route.func_args}\n")
                f.write(f"    at {route.file}:{route.line} ({route.func_name})\n\n")
        
        # Inaccessible Routes
        if inaccessible:
            f.write("INACCESSIBLE ROUTES:\n")
            f.write("-" * 80 + "\n")
            f.write("Routes that may be inaccessible due to conflicts:\n\n")
            for r in inaccessible:
                f.write(f"  {r.method} {r.path}\n")
                f.write(f"    at {r.file}:{r.line} ({r.func_name})\n")
            f.write("\n")
        
        f.write("=" * 80 + "\n")
        f.write("END OF REPORT\n")
        f.write("=" * 80 + "\n")


def write_report_json(filename: str, routes: List[Route], duplicates: List[Route], 
                      shadowing: List[Tuple[Route, Route]], unused_params: List[Tuple[Route, str]], 
                      inaccessible: List[Route]):
    """
    Write a JSON report of route analysis results.
    """
    def route_to_dict(r: Route) -> dict:
        return {
            "method": r.method,
            "path": r.path,
            "function": r.func_name,
            "file": r.file,
            "line": r.line,
            "func_args": r.func_args
        }
    
    report = {
        "summary": {
            "total_routes": len(routes),
            "duplicates_count": len(duplicates),
            "shadowing_count": len(shadowing),
            "unused_params_count": len(unused_params),
            "inaccessible_count": len(inaccessible)
        },
        "routes": [route_to_dict(r) for r in routes],
        "issues": {
            "duplicates": [route_to_dict(r) for r in duplicates],
            "shadowing": [
                {
                    "param_route": route_to_dict(param_route),
                    "static_route": route_to_dict(static_route)
                }
                for param_route, static_route in shadowing
            ],
            "unused_parameters": [
                {
                    "route": route_to_dict(route),
                    "unused_param": param
                }
                for route, param in unused_params
            ],
            "inaccessible": [route_to_dict(r) for r in inaccessible]
        }
    }
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
