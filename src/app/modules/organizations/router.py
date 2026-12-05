from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.dependencies import get_db
from app.modules.organizations.schemas import (
    OrganizationRegistration,
)
from app.modules.organizations import service


router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"],
)

# Endpoint to create a new organization
@router.post("", description="Create a new organization")
async def register_organization_endpoint(
    data: OrganizationRegistration,
    db: AsyncSession = Depends(get_db),
):
    return await service.register_organization_service(db, data)
