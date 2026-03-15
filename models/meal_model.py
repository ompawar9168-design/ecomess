from models.db import get_db_connection


def create_meal_session(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO meal_sessions (user_id)
        VALUES (?)
    """, (user_id,))

    meal_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return meal_id


def save_before_scan(meal_id, before_image, before_food_area):
    conn = get_db_connection()
    conn.execute("""
        UPDATE meal_sessions
        SET before_image = ?, before_food_area = ?
        WHERE id = ?
    """, (before_image, before_food_area, meal_id))
    conn.commit()
    conn.close()


def save_after_scan(meal_id, after_image, after_food_area, leftover_percentage, coins, result_color):
    conn = get_db_connection()
    conn.execute("""
        UPDATE meal_sessions
        SET after_image = ?, after_food_area = ?, leftover_percentage = ?, coins = ?, result_color = ?
        WHERE id = ?
    """, (after_image, after_food_area, leftover_percentage, coins, result_color, meal_id))
    conn.commit()
    conn.close()


def get_meal_session(meal_id):
    conn = get_db_connection()
    meal = conn.execute("""
        SELECT * FROM meal_sessions WHERE id = ?
    """, (meal_id,)).fetchone()
    conn.close()
    return meal


def get_user_meal_history(user_id):
    conn = get_db_connection()
    meals = conn.execute("""
        SELECT * FROM meal_sessions
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,)).fetchall()
    conn.close()
    return meals


def get_total_meals(user_id):
    conn = get_db_connection()
    result = conn.execute("""
        SELECT COUNT(*) AS total FROM meal_sessions
        WHERE user_id = ?
    """, (user_id,)).fetchone()
    conn.close()
    return result["total"]


def get_total_coins(user_id):
    conn = get_db_connection()
    result = conn.execute("""
        SELECT COALESCE(SUM(coins), 0) AS total FROM meal_sessions
        WHERE user_id = ?
    """, (user_id,)).fetchone()
    conn.close()
    return result["total"]


def get_latest_meal(user_id):
    conn = get_db_connection()
    meal = conn.execute("""
        SELECT * FROM meal_sessions
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id,)).fetchone()
    conn.close()
    return meal


def get_leaderboard_data():
    conn = get_db_connection()
    data = conn.execute("""
        SELECT 
            users.id,
            users.full_name,
            users.email,
            COALESCE(SUM(meal_sessions.coins), 0) AS total_coins,
            COUNT(meal_sessions.id) AS total_meals
        FROM users
        LEFT JOIN meal_sessions ON users.id = meal_sessions.user_id
        WHERE users.role = 'student'
        GROUP BY users.id, users.full_name, users.email
        ORDER BY total_coins DESC, total_meals DESC, users.full_name ASC
    """).fetchall()
    conn.close()
    return data