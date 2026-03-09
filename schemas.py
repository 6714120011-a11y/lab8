from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from enum import Enum
from datetime import datetime


# ==================== ENUMS ====================

class PokemonType(str, Enum):
    NORMAL = "normal"
    FIRE = "fire"
    WATER = "water"
    GRASS = "grass"
    ELECTRIC = "electric"
    ICE = "ice"
    FIGHTING = "fighting"
    POISON = "poison"
    GROUND = "ground"
    FLYING = "flying"
    PSYCHIC = "psychic"
    BUG = "bug"
    ROCK = "rock"
    GHOST = "ghost"
    DRAGON = "dragon"
    STEEL = "steel"
    FAIRY = "fairy"


# ==================== ABILITY ====================

class AbilityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=300)


class AbilityCreate(AbilityBase):
    pass


class Ability(AbilityBase):
    id: int
    
    class Config:
        from_attributes = True


# ==================== POKEMON ====================

class PokemonBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    pokedex_number: Optional[int] = Field(None, ge=1)
    pokemon_type: PokemonType
    secondary_type: Optional[PokemonType] = None
    hp: int = Field(..., ge=1, le=255)
    attack: int = Field(50, ge=1, le=255)
    defense: int = Field(50, ge=1, le=255)
    sp_attack: int = Field(50, ge=1, le=255)
    sp_defense: int = Field(50, ge=1, le=255)
    speed: int = Field(50, ge=1, le=255)
    height: Optional[int] = None
    weight: Optional[int] = None
    description: Optional[str] = Field(None, max_length=500)
    image_url: Optional[str] = None


class PokemonCreate(PokemonBase):
    ability_ids: Optional[List[int]] = []


class PokemonUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    pokedex_number: Optional[int] = Field(None, ge=1)
    pokemon_type: Optional[PokemonType] = None
    secondary_type: Optional[PokemonType] = None
    hp: Optional[int] = Field(None, ge=1, le=255)
    attack: Optional[int] = Field(None, ge=1, le=255)
    defense: Optional[int] = Field(None, ge=1, le=255)
    sp_attack: Optional[int] = Field(None, ge=1, le=255)
    sp_defense: Optional[int] = Field(None, ge=1, le=255)
    speed: Optional[int] = Field(None, ge=1, le=255)
    description: Optional[str] = None
    ability_ids: Optional[List[int]] = None


class Pokemon(PokemonBase):
    id: int
    abilities: List[Ability] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PokemonList(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    pokemon: List[Pokemon]


# ==================== USER ====================

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)


class User(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ==================== FAVORITE ====================

class FavoriteCreate(BaseModel):
    pokemon_id: int
    notes: Optional[str] = Field(None, max_length=200)


class FavoriteResponse(BaseModel):
    id: int
    pokemon: Pokemon
    notes: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== STATS ====================

class TypeStats(BaseModel):
    type_name: str
    count: int
    avg_hp: float
    avg_attack: float


class APIStats(BaseModel):
    total_pokemon: int
    total_users: int
    total_abilities: int
    types_distribution: List[TypeStats]
