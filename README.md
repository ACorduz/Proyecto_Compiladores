# Analizador Estático de Rutas FastAPI

Herramienta de análisis estático que detecta problemas comunes en rutas de APIs FastAPI usando técnicas de compiladores (parsing, AST, análisis semántico).

## 🎯 ¿Qué detecta?

- **🔴 Rutas Duplicadas**: Mismo método y path definidos múltiples veces
- **⚠️ Shadowing**: Rutas parametrizadas que ocultan rutas estáticas (ej: `/users/{id}` captura `/users/me`)
- **📌 Parámetros sin usar**: Parámetros de ruta no usados en la función
- **🚫 Rutas inaccesibles**: Conflictos en definiciones de routers

## 🚀 Instalación

```bash
pip install -r requirements.txt
```

Requiere: **Python 3.7+**

## 📖 Uso

### Análisis básico
```bash
python main.py mi_proyecto/
```

### Con visualización gráfica
```bash
python main.py mi_proyecto/ --graph
```

### Ver todas las opciones
```bash
python main.py --help
```

## 📊 Salida

El análisis genera:

- **`report.txt`**: Reporte legible con todos los problemas detectados
- **`report.json`**: Formato JSON para integración con CI/CD
- **`routes.dot`** *(opcional)*: Grafo de rutas (usa `--graph`)

## 🔍 Ejemplo

```python
# ❌ PROBLEMA: Shadowing
@app.get("/users/{id}")      # Línea 37
def get_user(id: int):
    return {"id": id}

@app.get("/users/me")         # Línea 44 - ¡Nunca se ejecutará!
def get_current_user():
    return {"me": True}
```

**El analizador detecta:**
```
SHADOWING ISSUES:
  GET /users/{id} (at api.py:37)
    may shadow
  GET /users/me (at api.py:44)
```

**Solución:** Definir `/users/me` ANTES de `/users/{id}`

## 🛠️ Técnicas de Compiladores

1. **Parsing**: Usa el módulo `ast` para parsear código Python
2. **AST**: Navega el árbol sintáctico buscando decoradores de rutas
3. **Análisis Semántico**: Detecta conflictos lógicos entre rutas

## 📁 Estructura

```
router-graph-analyzer/
├── main.py              # CLI principal
├── src/
│   ├── parser.py        # Parsing de código fuente (AST)
│   ├── analyzer.py      # Análisis semántico
│   ├── models.py        # Modelo de datos
│   ├── report.py        # Generación de reportes
│   └── graph.py         # Visualización opcional
└── example/
    └── api2.py          # Ejemplo con problemas
```

## 🎓 Proyecto de Compiladores

Este proyecto aplica conceptos de compiladores:

| Fase | Implementación |
|------|----------------|
| **Análisis Léxico** | `ast.parse()` tokeniza el código |
| **Análisis Sintáctico** | `ast.walk()` construye el AST |
| **Análisis Semántico** | Valida rutas y detecta conflictos |
| **Generación** | Genera formato DOT para Graphviz |

