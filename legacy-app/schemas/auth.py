from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class AdminAccountOut(BaseModel):
    id: int
    username: str
    display_name: str
    role: str
    role_codes: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)
    is_active: bool
    last_login_at: str | None
    created_at: str
    updated_at: str


class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    account: AdminAccountOut
