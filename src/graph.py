from typing import List, Dict, Set, Tuple
from .models import Route
import os
from collections import defaultdict


def get_method_color(method: str) -> str:
    """Retorna colores según el método HTTP"""
    colors = {
        'GET': '#3b82f6',      # azul
        'POST': '#10b981',     # verde
        'PUT': '#f59e0b',      # naranja
        'DELETE': '#ef4444',   # rojo
        'PATCH': '#8b5cf6',    # morado
    }
    return colors.get(method.upper(), '#6b7280')  # gris por defecto


def normalize_path(path: str) -> str:
    """Normaliza un path para comparación (sin parámetros)"""
    # Reemplaza {param} por un placeholder para comparar estructura
    parts = path.strip("/").split("/")
    normalized = []
    for part in parts:
        if part.startswith("{") and part.endswith("}"):
            normalized.append("{param}")
        else:
            normalized.append(part)
    return "/" + "/".join(normalized) if normalized else "/"


def routes_to_dot(routes: List[Route]) -> str:
    """
    Build a Graphviz DOT representation of routes with modern styling.
    Shows route hierarchy clearly without confusing connections.
    """
    lines = [
        'digraph Routes {',
        '  // Graph settings',
        '  rankdir=LR;',  # Left to Right para mejor legibilidad
        '  bgcolor="#0f172a";',
        '  splines=ortho;',  # Líneas ortogonales
        '  nodesep=0.8;',
        '  ranksep=2.0;',
        '',
        '  // Node defaults',
        '  node [',
        '    shape=box,',
        '    style="rounded,filled",',
        '    penwidth=0,',
        '    fontname="Segoe UI",',
        '    fontsize=11,',
        '    margin=0.35,',
        '    height=0.5',
        '  ];',
        '',
        '  // Edge defaults',
        '  edge [',
        '    color="#64748b",',
        '    penwidth=2.5,',
        '    arrowsize=0.8',
        '  ];',
        ''
    ]
    
    nodes: Dict[Tuple, str] = {}
    node_counter = 0
    
    # Organizar rutas por profundidad para mejor layout
    routes_by_depth: Dict[int, List[Route]] = defaultdict(list)
    for r in routes:
        parts = [p for p in r.path.strip("/").split("/") if p]
        depth = len(parts)
        routes_by_depth[depth].append(r)
    
    # Crear nodos organizados por profundidad
    for depth in sorted(routes_by_depth.keys()):
        lines.append(f'  // Depth {depth} routes')
        lines.append(f'  {{')
        lines.append(f'    rank=same;')
        
        for r in routes_by_depth[depth]:
            node_id = f"n{node_counter}"
            node_counter += 1
            
            # Color basado en el método HTTP
            fill_color = get_method_color(r.method)
            
            # Etiqueta simplificada y clara
            label = f"{r.method} {r.path}"
            
            lines.append(
                f'    {node_id} [label="{label}", '
                f'fillcolor="{fill_color}", fontcolor="#ffffff"];'
            )
            
            nodes[(r.method, r.path, r.file, r.line)] = node_id
        
        lines.append('  }')
        lines.append('')
    
    # Crear conexiones jerárquicas SOLO cuando tiene sentido
    lines.append('  // Route hierarchy (parent -> child)')
    edges: Set[Tuple[str, str]] = set()
    
    for parent in routes:
        parent_parts = [p for p in parent.path.strip("/").split("/") if p]
        parent_id = nodes[(parent.method, parent.path, parent.file, parent.line)]
        
        for child in routes:
            if parent == child:
                continue
            
            child_parts = [p for p in child.path.strip("/").split("/") if p]
            child_id = nodes[(child.method, child.path, child.file, child.line)]
            
            # Solo conectar si:
            # 1. El hijo tiene exactamente un nivel más de profundidad
            # 2. El path del hijo comienza con el path del padre
            if len(child_parts) == len(parent_parts) + 1:
                # Para root "/"
                if len(parent_parts) == 0:
                    edges.add((parent_id, child_id))
                # Para otros paths, verificar que coincidan las partes
                elif child_parts[:len(parent_parts)] == parent_parts:
                    edges.add((parent_id, child_id))
    
    # Escribir edges
    for u, v in sorted(edges):
        lines.append(f'  {u} -> {v};')
    
    if not edges:
        lines.append('  // No hierarchical connections found')
    
    lines.append('}')
    return "\n".join(lines)
