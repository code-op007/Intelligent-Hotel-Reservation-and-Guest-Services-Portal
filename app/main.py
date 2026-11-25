from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions import (
    DuplicateEntryError,
    EntityNotFoundError,
    ForeignKeyConstraintViolationError,
)
from app.route import all_routers

app = FastAPI(
    title="Intelligent Hotel Reservation and Guest Services Portal API",
    version="1.0.0",
    description=(
        "5-layer architectural backend with complete CRUD, real-time search, "
        "pagination, append-only audit trail, and relational integrity safeguards."
    ),
)


# Exception handlers
@app.exception_handler(ForeignKeyConstraintViolationError)
async def foreign_key_constraint_handler(
    request: Request, exc: ForeignKeyConstraintViolationError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "FOREIGN_KEY_RESTRICTION",
            "detail": exc.message,
        },
    )


@app.exception_handler(EntityNotFoundError)
async def entity_not_found_handler(
    request: Request, exc: EntityNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "NOT_FOUND",
            "detail": exc.message,
        },
    )


@app.exception_handler(DuplicateEntryError)
async def duplicate_entry_handler(
    request: Request, exc: DuplicateEntryError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "DUPLICATE_ENTRY",
            "detail": exc.message,
        },
    )


# Health check / root endpoint
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "online",
        "service": "Intelligent Hotel Reservation and Guest Services Portal API",
        "version": "1.0.0",
    }


# Register all 12 routers under /api/v1
for router in all_routers:
    app.include_router(router, prefix="/api/v1")
