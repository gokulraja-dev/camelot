import re
import unicodedata

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.organizations import repository
from app.modules.organizations.models import Organization
from app.modules.organizations.schemas import OrganizationCreate

# Method to generate a slug from the organization name
def generate_slug(name: str) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")

    slug = re.sub(r"[^a-zA-Z0-9]+", "-", name)

    return slug.strip("-").lower() or "organization"

# Method to register an organization with a unique slug
async def register_organization_service(
    db: AsyncSession,
    data: OrganizationCreate,
) -> Organization:

    name = " ".join(data.name.split())

    # Check if the organization name already exists
    existing_organization = await repository.get_by_name(db, name)

    if existing_organization:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Organization name already exists.",
        )

    # Generate a unique slug
    base_slug = generate_slug(name)
    slug = base_slug
    counter = 2

    while await repository.get_by_slug(db, slug):
        slug = f"{base_slug}-{counter}"
        counter += 1

    # Create a new organization
    organization = Organization(
        name=name,
        email=str(data.email),
        slug=slug,
    )

    org_response = await repository.create(db, organization)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "detail": "Organization created successfully.",
            "id": str(org_response.id),
            "name": org_response.name
        }
    )