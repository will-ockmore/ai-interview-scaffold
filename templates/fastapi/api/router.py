"""One router with EMPTY handlers. GOTCHA: logic never lives in handlers.

A handler's only jobs: parse/validate input, call a service, shape the response.
Anything else belongs in scaffold.services / scaffold.core so it stays testable
without spinning up HTTP.
"""

from fastapi import APIRouter, Depends

# from scaffold.services.example import ExampleService  # <- wire your service here

router = APIRouter(prefix="/items", tags=["items"])


def get_service():
    # GOTCHA: build deps here (clock, db session, service). Override in tests.
    raise NotImplementedError("wire up ExampleService()")


@router.get("/{item_id}")
async def read_item(item_id: int, service=Depends(get_service)):
    # No logic here. One line: delegate.
    return await service.get(item_id)


@router.post("/")
async def create_item(payload: dict, service=Depends(get_service)):
    return await service.create(payload)


# Mount in an app file:
#   app = FastAPI(); app.include_router(router)
