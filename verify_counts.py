import sqlite3

DB_PATH = "mock_data/school_erp.db"
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

tables = ['students', 'attendance', 'marks', 'fees', 'homework', 'timetable']
print("Overall Table Row Counts:")
for t in tables:
    c.execute(f"SELECT COUNT(*) FROM {t}")
    print(f"  {t}: {c.fetchone()[0]}")

print("\nAnupam Hegde (STU101) counts:")
for t in ['attendance', 'marks', 'fees', 'homework']:
    c.execute(f"SELECT COUNT(*) FROM {t} WHERE student_id=?", ('STU101',))
    print(f"  {t}: {c.fetchone()[0]}")

c.execute("SELECT COUNT(*) FROM timetable WHERE grade=?", ('10',))
print(f"  timetable (grade 10): {c.fetchone()[0]}")
