import argparse
from src.parser import extract_routes_from_path
from src.analyzer import find_duplicates, find_shadowing, find_unused_params, find_inaccessible_routes
from src.report import write_report_text, write_report_json
import os

def run_analysis(target_path: str, out_dir: str, generate_graph: bool = False):
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"Parsing Python files under: {target_path}")
    routes = extract_routes_from_path(target_path)
    print(f"Found {len(routes)} routes.")

    duplicates = find_duplicates(routes)
    shadowing = find_shadowing(routes)
    unused_params = find_unused_params(routes)
    inaccessible = find_inaccessible_routes(routes)

    text_report = os.path.join(out_dir, "report.txt")
    json_report = os.path.join(out_dir, "report.json")

    write_report_text(text_report, routes, duplicates, shadowing, unused_params, inaccessible)
    write_report_json(json_report, routes, duplicates, shadowing, unused_params, inaccessible)

    print(f"\nReports written to {out_dir}:")
    print(f" - {text_report}")
    print(f" - {json_report}")

    if generate_graph:
        from src.graph import routes_to_dot
        dot_file = os.path.join(out_dir, "routes.dot")
        dot = routes_to_dot(routes)
        with open(dot_file, "w", encoding="utf-8") as f:
            f.write(dot)
        print(f" - {dot_file}")
    
    print("\n✓ Analysis complete!")

def cli():
    parser = argparse.ArgumentParser(
        description="Analizador Estático de Rutas FastAPI - Detecta duplicados, shadowing y parámetros sin usar",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py example                    # Analizar directorio example
  python main.py example --graph            # Incluir visualización gráfica
  python main.py src/api --out reports      # Directorio de salida personalizado
        """
    )
    parser.add_argument("target", nargs="?", default="example", 
                       help="Target file or directory to analyze (default: example/)")
    parser.add_argument("--out", "-o", default="out_report", 
                       help="Output directory for reports (default: out_report)")
    parser.add_argument("--graph", "-g", action="store_true",
                       help="Generate graph visualization (.dot file)")
    args = parser.parse_args()
    
    target = args.target
    # if target is a file, analyze just that file. If dir, recurse.
    if os.path.isfile(target):
        target_path = os.path.dirname(os.path.abspath(target)) or "."
    else:
        target_path = target
    
    run_analysis(target_path, args.out, generate_graph=args.graph)

if __name__ == "__main__":
    cli()
