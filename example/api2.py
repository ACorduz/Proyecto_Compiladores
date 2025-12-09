from fastapi import FastAPI

app = FastAPI()


# -----------------------------
#   RUTAS PRINCIPALES
# -----------------------------
@app.get("/")
def root():
    """Ruta raíz de la aplicación"""
    return {"msg": "Welcome to API"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


# -----------------------------
#   RUTAS DE USUARIOS
# -----------------------------
@app.get("/users")
def list_users():
    """Lista todos los usuarios"""
    return ["user1", "user2"]


@app.post("/users")
def create_user(data: dict):
    """Crea un nuevo usuario"""
    return data


@app.get("/users/{id}")
def get_user(id: int):
    """Obtiene un usuario por ID"""
    return {"id": id}


# PROBLEMA: Shadowing - /users/me puede ser capturado por /users/{id}
@app.get("/users/me")
def get_current_user():
    """Obtiene el usuario actual autenticado"""
    return {"me": True}


@app.get("/users/{id}/posts")
def get_user_posts(id: int):
    """Obtiene los posts de un usuario"""
    return {"user_id": id, "posts": []}


@app.delete("/users/{id}")
def delete_user(id: int):
    """Elimina un usuario"""
    return {"deleted": id}


# -----------------------------
#   RUTAS DE PRODUCTOS
# -----------------------------
@app.get("/products")
def list_products():
    """Lista todos los productos"""
    return {"products": []}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    """Obtiene un producto específico"""
    return {"id": product_id}


@app.post("/products")
def create_product(data: dict):
    """Crea un nuevo producto"""
    return data


@app.get("/products/{product_id}/reviews")
def get_product_reviews(product_id: int):
    """Obtiene las reseñas de un producto"""
    return {"product_id": product_id, "reviews": []}


# PROBLEMA: Ruta duplicada
@app.get("/products")
def list_products_v2():
    """Esta es una ruta duplicada - causará conflicto"""
    return {"version": 2}
