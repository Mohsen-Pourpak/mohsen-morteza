from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.models.tenant import Tenant

class TenantRepository:
    @staticmethod
    async def get_by_domain(session: AsyncSession, domain: str) -> Optional[Tenant]:
        stmt = select(Tenant).where(Tenant.domain == domain)
        res = await session.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def list(session: AsyncSession, offset: int = 0, limit: int = 50) -> List[Tenant]:
        stmt = select(Tenant).order_by(Tenant.domain).offset(offset).limit(limit)
        res = await session.execute(stmt)
        return list(res.scalars().all())

    @staticmethod
    async def create(session: AsyncSession, tenant: Tenant) -> Tenant:
        session.add(tenant)
        await session.commit()
        await session.refresh(tenant)
        return tenant

    @staticmethod
    async def update(session: AsyncSession, domain: str, data: dict) -> Optional[Tenant]:
        stmt = (
            update(Tenant)
            .where(Tenant.domain == domain)
            .values(**data)
            .returning(Tenant)
        )
        res = await session.execute(stmt)
        updated = res.scalar_one_or_none()
        if updated:
            await session.commit()
        return updated

    @staticmethod
    async def delete_soft(session: AsyncSession, domain: str) -> bool:
        stmt = update(Tenant).where(Tenant.domain == domain).values(active=False)
        res = await session.execute(stmt)
        await session.commit()
        return res.rowcount > 0
