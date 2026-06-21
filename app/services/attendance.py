import datetime
from app.config import PRESENT_LIMIT_MINUTES, LATE_LIMIT_MINUTES

def calculate_attendance_status(session_start_time: datetime.datetime, checkin_time: datetime.datetime) -> str:
    """
    Calculates the attendance status based on the check-in time relative to the session start time.
    
    Rules:
    - Within 10 minutes: Present
    - 10 to 30 minutes: Late
    - After 30 minutes: Absent
    """
    time_diff = checkin_time - session_start_time
    diff_minutes = time_diff.total_seconds() / 60.0

    if diff_minutes <= PRESENT_LIMIT_MINUTES:
        return "Present"
    elif diff_minutes <= LATE_LIMIT_MINUTES:
        return "Late"
    else:
        return "Absent"
