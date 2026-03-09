from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

# Many-to-Many: Pokemon <-> Ability
pokemon_abilities = Table(
    "pokemon_abilities",
    Base.metadata,
    Column("pokemon_id", Integer, ForeignKey("pokemon.id")),
    Column("ability_id", Integer, ForeignKey("abilities.id"))
)


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")


class Pokemon(Base):
    __tablename__ = "pokemon"
    
    id = Column(Integer, primary_key=True, index=True)
    pokedex_number = Column(Integer, unique=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)
    pokemon_type = Column(String(20), nullable=False)
    secondary_type = Column(String(20), nullable=True)
    hp = Column(Integer, nullable=False)
    attack = Column(Integer, default=50)
    defense = Column(Integer, default=50)
    sp_attack = Column(Integer, default=50)
    sp_defense = Column(Integer, default=50)
    speed = Column(Integer, default=50)
    height = Column(Integer, nullable=True)  # in decimeters
    weight = Column(Integer, nullable=True)  # in hectograms
    description = Column(String(500), nullable=True)
    image_url = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    abilities = relationship("Ability", secondary=pokemon_abilities, back_populates="pokemon")


class Ability(Base):
    __tablename__ = "abilities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(300), nullable=True)
    
    pokemon = relationship("Pokemon", secondary=pokemon_abilities, back_populates="abilities")


class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pokemon_id = Column(Integer, ForeignKey("pokemon.id"), nullable=False)
    notes = Column(String(200), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="favorites")
    pokemon = relationship("Pokemon")
