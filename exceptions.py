from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError


class PokemonNotFoundError(Exception):
    def __init__(self, pokemon_id: int):
        self.pokemon_id = pokemon_id
        self.message = f"Pokemon with ID {pokemon_id} not found"


class DuplicatePokemonError(Exception):
    def __init__(self, name: str):
        self.name = name
        self.message = f"Pokemon '{name}' already exists"


async def pokemon_not_found_handler(request: Request, exc: PokemonNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "not_found",
            "message": exc.message,
            "pokemon_id": exc.pokemon_id
        }
    )


async def duplicate_pokemon_handler(request: Request, exc: DuplicatePokemonError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "duplicate",
            "message": exc.message
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "validation_error",
            "message": "Invalid input data",
            "details": exc.errors()
        }
    )

