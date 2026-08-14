from fastapi import APIRouter, Depends, HTTPException, Query,status
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.async_session import get_async_db
from app.db.session import get_db
from app.auth.dependencies import require_role
from app.models.user import User
from app.repositories import product_repository
from app.schemas.product_schema import CategoryRead, ProductRead,ProductCreate,CategoryCreate,ProductUpdate,CategoryUpdate
from app.services import product_service
from app.utils.exceptions import NotFoundError,BadRequestError

router = APIRouter(prefix="/api", tags=["Products & Categories"])


@router.get("/products", response_model=list[ProductRead])
def list_products(db: Session = Depends(get_db)):
    return product_service.list_products(db)


# /search declared before /{id} so it is not captured as an id.
@router.get("/products/search", response_model=list[ProductRead])
def search_products(
    name: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return product_service.search_products(db, name, category)


@router.get("/products/{product_id}", response_model=ProductRead)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    product = product_repository.get_product(db, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return product

@router.get("/categories", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    return product_service.list_categories(db)

@router.post("/admin/products", response_model=ProductCreate, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: Session = Depends(get_db),current_user: User=Depends(require_role("admin"))):
    return product_service.create_product(db, payload)


@router.delete("/products/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(id: int, db: Session = Depends(get_db),current_user: User=Depends(require_role("admin"))):
    try:
        product_service.delete_product(db, id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

@router.post("/admin/categories", response_model=CategoryCreate, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db),current_user: User=Depends(require_role("admin"))):
    return product_service.create_category(db, payload)

@router.put("/admin/products/{product_id}", response_model=ProductRead)
def update_product(product_id:int ,payload: ProductUpdate, db:Session =Depends(get_db),current_user: User=Depends(require_role("admin"))): 
    try:
        return product_service.update_product(db, product_id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except BadRequestError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@router.put("/admin/categories/{category_id}", response_model=CategoryRead,)
def update_category(category_id: int,payload: CategoryUpdate,db: Session = Depends(get_db),current_user: User=Depends(require_role("admin"))):
    try:
        return product_service.update_category(
            db=db,
            category_id=category_id,
            payload=payload,
        )

    except NotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except BadRequestError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

@router.delete("/categories/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(id: int, db: Session = Depends(get_db),current_user:User=Depends(require_role("admin"))):
    try:
        product_service.delete_category(db, id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc