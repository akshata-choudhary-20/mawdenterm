import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI

app = FastAPI()
database_path = Path(__file__).resolve().parent.parent / "college.db"


@app.get("/students")
def get_students(
    city: Optional[str] = None, min_marks: Optional[int] = None
) :
    query = "SELECT id, name, course, city, marks FROM students"
    conditions = []
    parameters = []

    if city is not None:
        conditions.append("city = ? COLLATE NOCASE")
        parameters.append(city)
    if min_marks is not None:
        conditions.append("marks >= ?")
        parameters.append(min_marks)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    with sqlite3.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        students = connection.execute(query, parameters).fetchall()

    return [dict(student) for student in students]