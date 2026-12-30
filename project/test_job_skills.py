from database import get_connection

connection = get_connection()
cursor = connection.cursor()

job_id = 1

sql = """
    SELECT s.skill_name
    FROM job_skills js
    JOIN skills s
    ON js.skill_id = s.skill_id
    WHERE js.job_id = :1
"""

cursor.execute(sql, (job_id,))

skills = cursor.fetchall()

print("Job Skills:")

for skill in skills:
    print(skill[0])

cursor.close()
connection.close()