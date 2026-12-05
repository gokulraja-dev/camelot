from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import User

# Method to retrieve a user by email.
async def get_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(
        select(User).where(
            func.lower(User.email) == email.lower()
        )
    )
    return result.scalar_one_or_none()


# Method to create a new user in the database.
async def create(db: AsyncSession, user: User) -> User:
    db.add(user)
    await db.flush()
    return user