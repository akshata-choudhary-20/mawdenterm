import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
class StudentUpdate(BaseModel):
    name: str
    course: str
    city: str
    marks: int = Field(..., ge=0, le=100)  
@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentUpdate):
    conn = sqlite3.connect("college.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE students
        SET name = ?, course = ?, city = ?, marks = ?
        WHERE id = ?
        """,
        (student.name, student.course, student.city, student.marks, student_id)
    )
    conn.commit()
    rows_updated = cursor.rowcount
    conn.close()

    if rows_updated == 0:
        raise HTTPException(status_code=404, detail="Student not found")

    return {"id": student_id, **student.model_dump()}

#Status Code for marks with 150 get the status code 422.
