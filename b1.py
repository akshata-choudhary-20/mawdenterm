import sqlite3

conn = sqlite3.connect('college.db')
cursor = conn.cursor()

query = """
select
    city, 
    COUNT(id) AS student_count, 
    ROUND(AVG(marks), 1) AS avg_marks
FROM students
GROUP BY city
ORDER BY avg_marks DESC;
"""

cursor.execute(query)
results = cursor.fetchall()

for city, count, avg_marks in results:
    print(f"City: {city} | Students: {count} | Average Marks: {avg_marks}")

conn.close()

#output
#City: Pali | Students: 2 | Average Marks: 90.0
#City: Udaipur | Students: 1 | Average Marks: 67.0
#City: Jaipur | Students: 2 | Average Marks: 54.0
#City: Jodhpur | Students: 1 | Average Marks: 45.0