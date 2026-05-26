import csv
import io

REQUIRED_COLUMNS = {"StudentID", "Name", "Department", "Section"}


def parse_student_csv(csv_content: str) -> list[dict]:
    """
    Parses CSV content into a list of student dicts.
    Validates required columns, strips whitespace, and skips blank rows.
    Raises ValueError for malformed input.
    """
    reader = csv.DictReader(io.StringIO(csv_content))

    if reader.fieldnames is None:
        raise ValueError("CSV file is empty or has no header row.")

    # Normalise header names (strip surrounding whitespace)
    normalised_headers = {h.strip() for h in reader.fieldnames}
    missing = REQUIRED_COLUMNS - normalised_headers
    if missing:
        raise ValueError(
            f"CSV is missing required columns: {', '.join(sorted(missing))}. "
            f"Expected: {', '.join(sorted(REQUIRED_COLUMNS))}"
        )

    students = []
    for row_num, row in enumerate(reader, start=2):  # row 1 = header
        # Strip whitespace from every field value
        row = {k.strip(): (v.strip() if v else "") for k, v in row.items()}

        # Skip completely blank rows
        if not any(row.values()):
            continue

        student_id = row.get("StudentID", "")
        full_name  = row.get("Name", "")

        if not student_id:
            raise ValueError(f"Row {row_num}: StudentID is required and cannot be blank.")
        if not full_name:
            raise ValueError(f"Row {row_num}: Name is required and cannot be blank.")

        students.append({
            "student_id": student_id,
            "full_name":  full_name,
            "department": row.get("Department", ""),
            "section":    row.get("Section", ""),
        })

    if not students:
        raise ValueError("CSV file contains no student data rows.")

    return students
