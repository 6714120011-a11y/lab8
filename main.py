from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import timedelta
from typing import Optional, List
from contextlib import asynccontextmanager

import models, schemas, crud, auth
from database import engine, get_db, SessionLocal
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    crud.init_sample_data(db)
    db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    description="""
## 🎮 Pokemon API

A complete RESTful API for Pokemon data management.

### Features:
- 🔐 **Authentication**: JWT-based user authentication
- 📦 **CRUD Operations**: Full Pokemon management
- ❤️ **Favorites**: Personal Pokemon favorites list
- 🔍 **Search & Filter**: Advanced querying options
- 📊 **Statistics**: Type distribution and stats
""",
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== ROOT ====================

@app.get("/", tags=["Root"])
def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "endpoints": {
            "pokemon": "/pokemon",
            "types": "/types",
            "abilities": "/abilities",
            "auth": "/register, /login",
            "favorites": "/favorites (auth required)"
        }
    }


# ==================== AUTH ====================

@app.post("/register", response_model=schemas.User, status_code=201, tags=["Auth"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    if auth.get_user_by_username(db, user.username):
        raise HTTPException(400, "Username already taken")
    if auth.get_user_by_email(db, user.email):
        raise HTTPException(400, "Email already registered")
    return auth.create_user(db, user)


@app.post("/login", response_model=schemas.Token, tags=["Auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login and get JWT token"""
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(401, "Invalid credentials")
    token = auth.create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me", response_model=schemas.User, tags=["Auth"])
async def get_me(user: models.User = Depends(auth.get_current_active_user)):
    """Get current user info"""
    return user


# ==================== POKEMON ====================

@app.get("/pokemon", response_model=schemas.PokemonList, tags=["Pokemon"])
def list_pokemon(
    pokemon_type: Optional[schemas.PokemonType] = None,
    search: Optional[str] = Query(None, description="Search by name"),
    min_hp: Optional[int] = Query(None, ge=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    sort_by: str = Query("id", regex="^(id|name|hp|attack|speed)$"),
    order: str = Query("asc", regex="^(asc|desc)$"),
    db: Session = Depends(get_db)
):
    """List all Pokemon with filtering and pagination"""
    pokemon_list, total = crud.get_all_pokemon(
        db, page=page, page_size=page_size,
        pokemon_type=pokemon_type.value if pokemon_type else None,
        search=search, min_hp=min_hp, sort_by=sort_by, order=order
    )
    total_pages = (total + page_size - 1) // page_size
    return {
        "total": total, "page": page, "page_size": page_size,
        "total_pages": total_pages, "pokemon": pokemon_list
    }


@app.get("/pokemon/{pokemon_id}", response_model=schemas.Pokemon, tags=["Pokemon"])
def get_pokemon(pokemon_id: int, db: Session = Depends(get_db)):
    """Get Pokemon by ID"""
    pokemon = crud.get_pokemon(db, pokemon_id)
    if not pokemon:
        raise HTTPException(404, "Pokemon not found")
    return pokemon


@app.post("/pokemon", response_model=schemas.Pokemon, status_code=201, tags=["Pokemon"])
def create_pokemon(
    pokemon: schemas.PokemonCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_active_user)
):
    """Create new Pokemon (auth required)"""
    if crud.get_pokemon_by_name(db, pokemon.name):
        raise HTTPException(400, f"Pokemon '{pokemon.name}' already exists")
    return crud.create_pokemon(db, pokemon)


@app.put("/pokemon/{pokemon_id}", response_model=schemas.Pokemon, tags=["Pokemon"])
def update_pokemon(
    pokemon_id: int,
    pokemon: schemas.PokemonUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_active_user)
):
    """Update Pokemon (auth required)"""
    updated = crud.update_pokemon(db, pokemon_id, pokemon)
    if not updated:
        raise HTTPException(404, "Pokemon not found")
    return updated


@app.delete("/pokemon/{pokemon_id}", tags=["Pokemon"])
def delete_pokemon(
    pokemon_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_active_user)
):
    """Delete Pokemon (auth required)"""
    deleted = crud.delete_pokemon(db, pokemon_id)
    if not deleted:
        raise HTTPException(404, "Pokemon not found")
    return {"message": f"Deleted {deleted.name}"}


# ==================== TYPES ====================

@app.get("/types", tags=["Types"])
def list_types():
    """List all Pokemon types"""
    return {"types": [t.value for t in schemas.PokemonType]}


@app.get("/types/{type_name}", tags=["Types"])
def get_pokemon_by_type(type_name: schemas.PokemonType, db: Session = Depends(get_db)):
    """Get all Pokemon of a specific type"""
    pokemon = crud.get_pokemon_by_type(db, type_name.value)
    return {"type": type_name.value, "count": len(pokemon), "pokemon": pokemon}


# ==================== FAVORITES ====================

@app.get("/favorites", tags=["Favorites"])
async def get_favorites(
    user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's favorite Pokemon"""
    favorites = crud.get_user_favorites(db, user.id)
    return {"count": len(favorites), "favorites": favorites}


@app.post("/favorites", status_code=201, tags=["Favorites"])
async def add_favorite(
    fav: schemas.FavoriteCreate,
    user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add Pokemon to favorites"""
    pokemon = crud.get_pokemon(db, fav.pokemon_id)
    if not pokemon:
        raise HTTPException(404, "Pokemon not found")
    
    result = crud.add_favorite(db, user.id, fav.pokemon_id, fav.notes)
    if not result:
        raise HTTPException(400, "Already in favorites")
    return {"message": f"Added {pokemon.name} to favorites"}


@app.delete("/favorites/{pokemon_id}", tags=["Favorites"])
async def remove_favorite(
    pokemon_id: int,
    user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    """Remove Pokemon from favorites"""
    if not crud.remove_favorite(db, user.id, pokemon_id):
        raise HTTPException(404, "Not in favorites")
    return {"message": "Removed from favorites"}


# ==================== STATS ====================

@app.get("/stats", response_model=schemas.APIStats, tags=["Stats"])
def get_stats(db: Session = Depends(get_db)):
    """Get API statistics"""
    return crud.get_api_stats(db)
