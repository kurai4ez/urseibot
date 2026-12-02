class ScheduleRepository:

    def __init__(self, db):
        self.db = db

    async def get_hash(self, group_name: str):
        async with self.db.pool.acquire() as conn:
            return await conn.fetchval(
                """
                SELECT schedule_hash
                FROM schedule_cache
                WHERE group_name = $1
                """,
                group_name,
            )

    async def save_hash(
        self,
        group_name: str,
        schedule_hash: str,
    ):
        async with self.db.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO schedule_cache (
                    group_name,
                    schedule_hash
                )
                VALUES ($1, $2)
                ON CONFLICT (group_name)
                DO UPDATE SET
                    schedule_hash = EXCLUDED.schedule_hash,
                    updated_at = NOW()
                """,
                group_name,
                schedule_hash,
            )