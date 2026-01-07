# app/api/tenants.py
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.core.db import get_session
from app.core.config import settings
from app.core.utils import validate_domain, normalize_domain
from app.schemas.tenant import TenantOut, TenantCreate, TenantUpdate
from app.services.tenant import resolve_tenant, create_tenant, update_tenant, deactivate_tenant
from app.repositories.tenant_repo import TenantRepository

router = APIRouter(prefix="/tenants", tags=["tenants"])

def extract_host_param(host: str | None, x_forwarded_host: str | None) -> Optional[str]:
    raw = host or x_forwarded_host
    if not raw:
        return None
    return normalize_domain(raw)

@router.get("/resolve", response_model=TenantOut)
async def resolve(
    response: Response,
    host: str = Query(None, description="Domain to resolve (optional if using proxy headers)"),
    x_forwarded_host: Optional[str] = Header(None, convert_underscores=False),
    if_none_match: Optional[str] = Header(None, alias="If-None-Match"),
    session: AsyncSession = Depends(get_session),
):
    domain = extract_host_param(host, x_forwarded_host)
    if not domain or not validate_domain(domain):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or missing host")

    tenant = await resolve_tenant(session, domain)
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")

    if settings.ENABLE_HTTP_CACHE and if_none_match and if_none_match.strip('"') == tenant.etag:
        # Conditional GET
        response.headers["ETag"] = f'"{tenant.etag}"'
        response.headers["Cache-Control"] = f"public, max-age={settings.TENANT_CACHE_TTL_SECONDS}, stale-while-revalidate={settings.TENANT_CACHE_SWR_SECONDS}"
        return Response(status_code=status.HTTP_304_NOT_MODIFIED)

    response.headers["ETag"] = f'"{tenant.etag}"'
    response.headers["Cache-Control"] = f"public, max-age={settings.TENANT_CACHE_TTL_SECONDS}, stale-while-revalidate={settings.TENANT_CACHE_SWR_SECONDS}"
    response.headers["CDN-Cache-Control"] = response.headers["Cache-Control"]
    return tenant

@router.get("", response_model=List[TenantOut])
async def list_tenants(
    session: AsyncSession = Depends(get_session),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    items = await TenantRepository.list(session, offset=offset, limit=limit)
    return [TenantOut(
        domain=i.domain,
        client_id=i.client_id,
        brand_name=i.brand_name,
        active=i.active,
        theme_config=i.theme_config,
        script_in_head=i.script_in_head,
        script_in_body=i.script_in_body,
        etag="",
    ) for i in items]

@router.post("", response_model=TenantOut, status_code=201)
async def create(payload: TenantCreate, session: AsyncSession = Depends(get_session)):
    domain = normalize_domain(payload.domain)
    if not validate_domain(domain):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid domain")
    existing = await TenantRepository.get_by_domain(session, domain)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tenant already exists")
    created = await create_tenant(
        session=session,
        domain=domain,
        client_id=payload.client_id,
        theme_config=payload.theme_config,
        brand_name=payload.brand_name,
        script_in_head=payload.script_in_head,
        script_in_body=payload.script_in_body,
    )
    return created

@router.put("/{domain}", response_model=TenantOut)
async def update(domain: str, payload: TenantUpdate, session: AsyncSession = Depends(get_session)):
    domain = normalize_domain(domain)
    if not validate_domain(domain):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid domain")

    data = payload.model_dump(exclude_unset=True)
    updated = await update_tenant(session, domain, data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return updated

@router.delete("/{domain}", status_code=204)
async def deactivate(domain: str, session: AsyncSession = Depends(get_session)):
    domain = normalize_domain(domain)
    if not validate_domain(domain):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid domain")
    ok = await deactivate_tenant(session, domain)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
