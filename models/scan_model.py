from models.db import get_db_connection


def save_scan(user_id, image_path, leftover_percentage, result_color, coins_earned):
    conn = get_db_connection()
    conn.execute("""
        INSERT INTO scans (user_id, image_path, leftover_percentage, result_color, coins_earned)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, image_path, leftover_percentage, result_color, coins_earned))
    conn.commit()
    conn.close()


def get_total_scans(user_id):
    conn = get_db_connection()
    result = conn.execute(
        "SELECT COUNT(*) AS total FROM scans WHERE user_id = ?",
        (user_id,)
    ).fetchone()
    conn.close()
    return result["total"]


def get_total_coins(user_id):
    conn = get_db_connection()
    result = conn.execute(
        "SELECT SUM(coins_earned) AS total FROM scans WHERE user_id = ?",
        (user_id,)
    ).fetchone()
    conn.close()
    return result["total"] if result["total"] else 0


def get_latest_scan(user_id):
    conn = get_db_connection()
    result = conn.execute("""
        SELECT image_path, leftover_percentage, result_color, coins_earned, scan_time
        FROM scans
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id,)).fetchone()
    conn.close()
    return result


def get_user_scan_history(user_id):
    conn = get_db_connection()
    results = conn.execute("""
        SELECT id, image_path, leftover_percentage, result_color, coins_earned, scan_time
        FROM scans
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,)).fetchall()
    conn.close()
    return results


def get_leaderboard_data():
    conn = get_db_connection()
    results = conn.execute("""
        SELECT 
            users.id,
            users.full_name,
            users.email,
            COALESCE(SUM(scans.coins_earned), 0) AS total_coins,
            COUNT(scans.id) AS total_scans
        FROM users
        LEFT JOIN scans ON users.id = scans.user_id
        GROUP BY users.id, users.full_name, users.email
        ORDER BY total_coins DESC, total_scans DESC, users.full_name ASC
    """).fetchall()
    conn.close()
    return results


def get_admin_stats():
    conn = get_db_connection()

    total_users = conn.execute("""
        SELECT COUNT(*) AS total_users FROM users
    """).fetchone()["total_users"]

    total_scans = conn.execute("""
        SELECT COUNT(*) AS total_scans FROM scans
    """).fetchone()["total_scans"]

    total_coins = conn.execute("""
        SELECT COALESCE(SUM(coins_earned), 0) AS total_coins FROM scans
    """).fetchone()["total_coins"]

    avg_leftover = conn.execute("""
        SELECT COALESCE(AVG(leftover_percentage), 0) AS avg_leftover FROM scans
    """).fetchone()["avg_leftover"]

    total_leftover = conn.execute("""
        SELECT COALESCE(SUM(leftover_percentage), 0) AS total_leftover FROM scans
    """).fetchone()["total_leftover"]

    conn.close()

    total_food_saved = max(0, round(total_scans * 100 - total_leftover, 2))

    return {
        "total_users": total_users,
        "total_scans": total_scans,
        "total_coins": total_coins,
        "avg_leftover": round(avg_leftover, 2),
        "total_food_saved": total_food_saved
    }


def get_best_users(limit=5):
    conn = get_db_connection()
    results = conn.execute("""
        SELECT 
            users.full_name,
            users.email,
            COALESCE(SUM(scans.coins_earned), 0) AS total_coins,
            COUNT(scans.id) AS total_scans,
            COALESCE(AVG(scans.leftover_percentage), 0) AS avg_leftover
        FROM users
        LEFT JOIN scans ON users.id = scans.user_id
        GROUP BY users.id, users.full_name, users.email
        ORDER BY total_coins DESC, avg_leftover ASC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return results


def get_most_wasteful_users(limit=5):
    conn = get_db_connection()
    results = conn.execute("""
        SELECT 
            users.full_name,
            users.email,
            COUNT(scans.id) AS total_scans,
            COALESCE(AVG(scans.leftover_percentage), 0) AS avg_leftover,
            COALESCE(SUM(scans.coins_earned), 0) AS total_coins
        FROM users
        JOIN scans ON users.id = scans.user_id
        GROUP BY users.id, users.full_name, users.email
        HAVING COUNT(scans.id) > 0
        ORDER BY avg_leftover DESC, total_scans DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return results