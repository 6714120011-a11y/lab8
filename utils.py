from typing import TypeVar, Generic, List, Optional
from pydantic import BaseModel
from fastapi import Query

T = TypeVar('T')


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response"""
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class PaginationParams:
    """Dependency สำหรับ pagination parameters"""
    def __init__(
        self,
        page: int = Query(1, ge=1, description="Page number"),
        page_size: int = Query(10, ge=1, le=100, description="Items per page")
    ):
        self.page = page
        self.page_size = page_size
        self.skip = (page - 1) * page_size


def paginate(items: List[T], total: int, params: PaginationParams) -> dict:
    """สร้าง paginated response"""
    total_pages = (total + params.page_size - 1) // params.page_size
    
    return {
        "items": items,
        "total": total,
        "page": params.page,
        "page_size": params.page_size,
        "total_pages": total_pages,
        "has_next": params.page < total_pages,
        "has_prev": params.page > 1
    }


# ใช้ใน endpoint:
# @app.get("/pokemon")
# def get_pokemon(pagination: PaginationParams = Depends()):
#     items, total = crud.get_all(pagination.skip, pagination.page_size)
#     return paginate(items, total, pagination)
