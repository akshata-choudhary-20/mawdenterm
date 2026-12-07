import sqlite3

conn = sqlite3.connect('college.db')
cursor = conn.cursor()
def search_students(conn, text):
    cursor = conn.cursor()
    
    query = "SELECT name, city FROM students WHERE name LIKE ?"
    cursor.execute(query, (f"%{text}%",))
    return cursor.fetchall()


print(search_students(conn, "ra"))
#output
[('Rahul', 'Jodhpur'), ('Karan', 'Jaipur')]

#what will go wrong 
''' it will cause a SQL Injection bug, because we are using + for user input directly in the sql query.
so When a user types x' or '1'='1, then because of single quote  the database willthink that the name has ended and the rest of the text is the an SQL command. 
also since '1'='1' is always true, the database will return  every single student's data in the table instead of just one.'''

