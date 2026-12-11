from app.db import query

IMMEDIATE = "immediate"
SUMMARY = "summary"
DELIVERIES = (IMMEDIATE, SUMMARY)


async def find_delivery(email, client=None):
    """How this person wants notification emails. 'immediate' unless they chose otherwise."""
    run_query = client.query if client else query
    result = await run_query("SELECT delivery FROM email_preference WHERE email = LOWER($1)", [email])

    return result.rows[0]["delivery"] if result.rows else IMMEDIATE


async def save_delivery(email, delivery):
    if delivery not in DELIVERIES:
        raise ValueError("Unknown delivery")

    await query(
        """INSERT INTO email_preference (email, delivery) VALUES (LOWER($1), $2)
           ON CONFLICT (email) DO UPDATE SET delivery = EXCLUDED.delivery, updated_at = NOW()""",
        [email, delivery],
    )


async def find_setting_overrides():
    """The email settings Academic Affairs changed, as {key: stored text}."""
    result = await query("SELECT key, value FROM email_setting")

    return {row["key"]: row["value"] for row in result.rows}


async def save_setting(key, value, staff_id):
    await query(
        """INSERT INTO email_setting (key, value, updated_by_staff_id) VALUES ($1, $2, $3)
           ON CONFLICT (key) DO UPDATE
           SET value = EXCLUDED.value, updated_at = NOW(), updated_by_staff_id = EXCLUDED.updated_by_staff_id""",
        [key, value, staff_id],
    )
