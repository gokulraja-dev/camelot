from pydantic import BaseModel, EmailStr, Field

# Pydantic model for registering an organization with validation constraints.
class OrganizationRegistration(BaseModel):
    org_name: str = Field(min_length=2, max_length=150)
    org_email: EmailStr

    owner_name: str = Field(min_length=2, max_length=150)
    owner_email: EmailStr
    owner_password: str = Field(min_length=8, max_length=128)