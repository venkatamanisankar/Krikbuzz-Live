
from fastapi import APIRouter, Depends

from app.dependencies import get_admin_user
from app.models import User
from app.simulator import trigger_next_delivery


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)


@router.post("/simulate")
async def trigger_simulation(
    current_user: User = Depends(get_admin_user)
):
    trigger_next_delivery()

    return {
        "status": "success",
        "message": "Admin requested an immediate cricket delivery.",
        "requested_by": current_user.username
    }
