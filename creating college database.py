import sqlite3
conn= sqlite3.connect("college.db")
cur=conn.cursor()
cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        course TEXT,
        city TEXT,
        marks INTEGER
    )
""")
cur.executemany(
    'INSERT INTO students(id, name, course, city, marks) VALUES (?,?,?,?,?)',
    [
        (1,'Aman', 'BSc','Jaipur',78),
        (2,'Priya', 'BCA','Pali',88),
        (3,'Rahul', 'BSc','Jodhpur',45),
        (4,'Sneha', 'BSc','Pali',92),
        (5,'Karan', 'BCA','Jaipur',30),
        (6,'Meera', 'BCA','Udaipur',67)

    ]
)

conn.commit()
conn.close()




    