from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.organizations.models import Organization

# Method to retrieve an organization by its name.
async def get_by_name(db: AsyncSession, name: str) -> Organization | None:
    result = await db.execute(
        select(Organization).where(
            func.lower(Organization.name) == name.lower()
        )
    )
    return result.scalar_one_or_none()

# Method to retrieve an organization by its slug.
async def get_by_slug(db: AsyncSession, slug: str) -> Organization | None:
    result = await db.execute(
        select(Organization).where(Organization.slug == slug)
    )
    return result.scalar_one_or_none()

# Method to create a new organization in the database.
async def create(db: AsyncSession, organization: Organization) -> Organization:
    db.add(organization)
    await db.commit()
    await db.refresh(organization)
    return organization