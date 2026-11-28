from app.database.session import query


async def expire_images(db):
    await query(
        db,
        "UPDATE scene_drafts SET image=NULL WHERE image IS NOT NULL AND image_expires_at<=now()",
    )
    await query(
        db,
        """
        DELETE FROM scene_upload_usage WHERE game_day < (now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date - 7
    """,
    )
