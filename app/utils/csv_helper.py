import csv
import io

def parse_student_csv(csv_content: str) -> list[dict]:
    """
    Parses a CSV string of student data.
    Expected header: StudentID, Name, Department, Section
    Returns a list of dicts.
    """
    # Use io.StringIO to read the string like a file
    f = io.StringIO(csv_content.strip())
    reader = csv.DictReader(f)
    
    students = []
    
    # Normalize headers
    fieldnames = reader.fieldnames if reader.fieldnames else []
    headers_map = {}
    for header in fieldnames:
        clean = header.strip().lower()
        if clean in ("studentid", "student_id", "student id"):
            headers_map["student_id"] = header
        elif clean in ("name", "fullname", "full name", "full_name"):
            headers_map["full_name"] = header
        elif clean in ("department", "dept"):
            headers_map["department"] = header
        elif clean in ("section", "sec"):
            headers_map["section"] = header

    required_keys = {"student_id", "full_name", "department", "section"}
    if not required_keys.issubset(headers_map.keys()):
        missing = required_keys - headers_map.keys()
        raise ValueError(f"Invalid CSV structure. Missing columns: {', '.join(missing)}")

    for row_idx, row in enumerate(reader, start=1):
        student_id = row.get(headers_map["student_id"], "").strip()
        full_name = row.get(headers_map["full_name"], "").strip()
        department = row.get(headers_map["department"], "").strip()
        section = row.get(headers_map["section"], "").strip()

        if not student_id or not full_name or not department or not section:
            raise ValueError(f"Missing values at row {row_idx}: all fields must be populated.")

        students.append({
            "student_id": student_id,
            "full_name": full_name,
            "department": department,
            "section": section
        })

    return students
