def get_reward_details(leftover_percentage):
    leftover_percentage = float(leftover_percentage)

    if leftover_percentage <= 10:
        return {
            "status_color": "green",
            "coins_earned": 10,
            "feedback_message": "Excellent! You finished almost everything and reduced food waste."
        }

    elif leftover_percentage <= 25:
        return {
            "status_color": "green",
            "coins_earned": 7,
            "feedback_message": "Good job! Very little food was left on the plate."
        }

    elif leftover_percentage <= 50:
        return {
            "status_color": "yellow",
            "coins_earned": 3,
            "feedback_message": "Warning: A noticeable amount of food is left. Try to take only what you can finish."
        }

    else:
        return {
            "status_color": "red",
            "coins_earned": 0,
            "feedback_message": "Too much food waste detected. Please avoid wasting food."
        }