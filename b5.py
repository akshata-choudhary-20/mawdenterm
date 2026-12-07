import sqlite3
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_db_connection():
    conn = sqlite3.connect("college.db")
    conn.row_factory = sqlite3.Row 
    return conn


@app.get("/students/{student_id}", response_class=HTMLResponse)
def get_student(request: Request, student_id: int):
    conn = get_db_connection()
    student = conn.execute(
        "SELECT id, name, course, city, marks FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()
    conn.close()

    if student is None:
        return templates.TemplateResponse(
            "not_found.html",
            {"request": request, "student_id": student_id},
            status_code=404
        )

    return templates.TemplateResponse(
        "detail.html",
        {"request": request, "student": student}
    )
    