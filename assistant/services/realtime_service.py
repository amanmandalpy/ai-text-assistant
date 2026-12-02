from datetime import datetime
from zoneinfo import ZoneInfo


def get_realtime_answer(user_text):
    text = user_text.lower().strip()

    current_datetime = datetime.now(ZoneInfo("Asia/Kolkata"))

    current_time = current_datetime.strftime("%I:%M:%S %p")
    current_date = current_datetime.strftime("%d-%m-%Y")
    day = current_datetime.strftime("%A")

    time_questions = [
        "what time is it",
        "current time",
        "time right now",
        "time now",
        "what is the time",
        "abhi kitne baje",
        "abhi ka time",
    ]

    date_questions = [
        "what is today's date",
        "what is the date today",
        "current date",
        "today's date",
        "aaj ki date",
        "aaj ka date",
    ]

    if any(question in text for question in time_questions):
        return f"Current time in India: {current_time}\n" f"Date: {current_date}"

    if any(question in text for question in date_questions):
        return f"Today's date: {current_date}\n" f"Day: {day}"

    return None
