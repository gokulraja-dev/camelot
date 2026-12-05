import re
import unicodedata

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.organizations import repository
from app.utils.security import hash_password
from app.modules.organizations.models import Organization, OrganizationMembership
from app.modules.organizations.schemas import OrganizationRegistration
from app.modules.users import repository as user_repository
from app.modules.users.models import User

# Method to generate a slug from the organization name
def generate_slug(name: str) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")

    slug = re.sub(r"[^a-zA-Z0-9]+", "-", name)

    return slug.strip("-").lower() or "organization"

# Method to register an organization and its owner
async def register_organization_service(
    db: AsyncSession,
    data: OrganizationRegistration,
):

    organization_name = " ".join(data.org_name.split())
    owner_name = " ".join(data.owner_name.split())
    owner_email = str(data.owner_email).lower()

    async with db.begin():

        # Check if the organization name already exists
        existing_organization = await repository.get_by_name(
            db, organization_name
        )

        if existing_organization:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Organization name already exists.",
            )

        # Check if the owner email already exists
        existing_user = await user_repository.get_by_email(
            db, owner_email
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User email already exists.",
            )

        # Generate a unique organization slug
        base_slug = generate_slug(organization_name)
        slug = base_slug[:100]
        counter = 2

        while await repository.get_by_slug(db, slug):
            suffix = f"-{counter}"
            slug = f"{base_slug[:100 - len(suffix)].rstrip('-')}{suffix}"
            counter += 1

        # Create organization
        organization = Organization(
            name=organization_name,
            email=str(data.org_email),
            slug=slug,
        )

        organization = await repository.create(db, organization)

        # Create organization owner
        user = User(
            full_name=owner_name,
            email=owner_email,
            password_hash=hash_password(data.owner_password),
        )

        user = await user_repository.create(db, user)

        # Create organization membership
        membership = OrganizationMembership(
            organization_id=organization.id,
            user_id=user.id,
            role="owner",
        )

        await repository.create_membership(db, membership)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={
            "message": "Organization and owner registered successfully.",
            "organization": {
                "id": str(organization.id),
                "name": organization.name,
                "slug": organization.slug,
                "email": organization.email,
            },
            "owner": {
                "id": str(user.id),
                "full_name": user.full_name,
                "email": user.email,
            },
        },
    )
