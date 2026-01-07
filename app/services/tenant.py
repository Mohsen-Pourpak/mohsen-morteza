# app/services/tenants.py
import json
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.tenant_repo import TenantRepository
from app.core.cache import get_redis, tenant_cache_key
from app.core.utils import compute_etag, normalize_domain
from app.schemas.tenant import TenantOut, ThemeConfig
from app.models.tenant import Tenant
from app.core.config import settings
import uuid

def to_out_model(t: Tenant) -> TenantOut:
    payload = {
        "domain": t.domain,
        "client_id": t.client_id,
        "brand_name": t.brand_name,
        "active": t.active,
        "theme_config": t.theme_config,
        "script_in_head": t.script_in_head,
        "script_in_body": t.script_in_body,
    }
    etag = compute_etag(payload)
    return TenantOut(**payload, etag=etag)

async def resolve_tenant(session: AsyncSession, domain: str) -> Optional[TenantOut]:
    domain = normalize_domain(domain)
    r = await get_redis()
    key = tenant_cache_key(domain)
    cached = await r.get(key)
    if cached:
        try:
            data = json.loads(cached)
            return TenantOut(**data)
        except Exception:
            # fallthrough
            pass

    t = await TenantRepository.get_by_domain(session, domain)
    if t is None or not t.active:
        return None
    out = to_out_model(t)
    await r.setex(key, settings.TENANT_CACHE_TTL_SECONDS, out.model_dump_json())
    return out

async def invalidate_tenant_cache(domain: str):
    r = await get_redis()
    await r.delete(tenant_cache_key(normalize_domain(domain)))

async def create_tenant(session: AsyncSession, domain: str, client_id: UUID, theme_config: ThemeConfig,
                        brand_name: Optional[str], script_in_head: Optional[str], script_in_body: Optional[str]) -> TenantOut:
    t = Tenant(
        domain=normalize_domain(domain),
        client_id=uuid.UUID(str(client_id)),
        theme_config=theme_config.model_dump(),
        brand_name=brand_name,
        active=True,
        script_in_head=script_in_head,
        script_in_body=script_in_body,
    )
    created = await TenantRepository.create(session, t)
    await invalidate_tenant_cache(created.domain)
    return to_out_model(created)

async def update_tenant(session: AsyncSession, domain: str, data: dict) -> Optional[TenantOut]:
    # Normalize and map ThemeConfig if present
    if "theme_config" in data and isinstance(data["theme_config"], dict):
        data["theme_config"] = data["theme_config"]
    updated = await TenantRepository.update(session, normalize_domain(domain), data)
    if not updated:
        return None
    await invalidate_tenant_cache(domain)
    return to_out_model(updated)

async def deactivate_tenant(session: AsyncSession, domain: str) -> bool:
    ok = await TenantRepository.delete_soft(session, normalize_domain(domain))
    await invalidate_tenant_cache(domain)
    return ok
