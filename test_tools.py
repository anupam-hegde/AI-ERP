import sys
sys.path.insert(0, ".")
from app.tools.erp_tools import (
    get_attendance_summary,
    get_marks_records,
    get_fee_status,
    get_pending_homework,
    get_timetable_schedule,
)

print("=" * 60)
print("1. get_attendance_summary('STU101')")
print("=" * 60)
result = get_attendance_summary("STU101")
for k, v in result.items():
    print(f"  {k}: {v}")

print("\n" + "=" * 60)
print("2. get_marks_records('STU101', 'Mathematics')")
print("=" * 60)
result = get_marks_records("STU101", "Mathematics")
if len(result) <= 3:
    for r in result:
        print(f"  {r}")
else:
    print(f"  Returned {len(result)} records")
    print(f"  Sample: {result[0]}")

print("\n" + "=" * 60)
print("3. get_fee_status('STU101')")
print("=" * 60)
result = get_fee_status("STU101")
if len(result) <= 3:
    for r in result:
        print(f"  {r}")
else:
    print(f"  Returned {len(result)} records")
    print(f"  Sample record: {result[0]}")
    print(f"  Summary: {result[0].get('summary')}")

print("\n" + "=" * 60)
print("4. get_pending_homework('STU101')")
print("=" * 60)
result = get_pending_homework("STU101")
if len(result) <= 3:
    for r in result:
        print(f"  {r}")
else:
    print(f"  Returned {len(result)} records")
    print(f"  Sample: {result[0]}")

print("\n" + "=" * 60)
print("5. get_timetable_schedule('STU101', 'Monday')")
print("=" * 60)
result = get_timetable_schedule("STU101", "Monday")
for r in result:
    print(f"  {r}")

print("\n" + "=" * 60)
print("6. get_timetable_schedule('STU101', 'Tomorrow')")
print("=" * 60)
result = get_timetable_schedule("STU101", "Tomorrow")
for r in result:
    print(f"  {r}")