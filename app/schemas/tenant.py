# app/schemas/tenant.py
from pydantic import BaseModel, Field, UUID4
from typing import Optional, Dict, Any

class ThemeConfig(BaseModel):
    primary: str = Field(..., description="Primary color (e.g., #6F00FF)")
    secondary: str = Field(..., description="Secondary color")
    accent: Optional[str] = None
    font_family: Optional[str] = None
    logo_url: Optional[str] = None
    favicon_url: Optional[str] = None
    layout_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class TenantOut(BaseModel):
    domain: str
    client_id: UUID4
    brand_name: Optional[str] = None
    active: bool
    theme_config: ThemeConfig
    script_in_head: Optional[str] = None
    script_in_body: Optional[str] = None
    etag: str

class TenantCreate(BaseModel):
    domain: str
    client_id: UUID4
    theme_config: ThemeConfig
    brand_name: Optional[str] = None
    script_in_head: Optional[str] = None
    script_in_body: Optional[str] = None

class TenantUpdate(BaseModel):
    client_id: Optional[UUID4] = None
    theme_config: Optional[ThemeConfig] = None
    brand_name: Optional[str] = None
    active: Optional[bool] = None
    script_in_head: Optional[str] = None
    script_in_body: Optional[str] = None
