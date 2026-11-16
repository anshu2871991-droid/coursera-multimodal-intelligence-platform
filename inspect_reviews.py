
import sqlite3

connection = sqlite3.connect("data/reviews.db")
cursor = connection.cursor()

print("REVIEW TABLE COLUMNS:")

for column in cursor.execute(
    "PRAGMA table_info(educator_reviews)"
).fetchall():
    print(column[1])

print("\nLATEST REVIEW:")

cursor.execute("""
    SELECT * FROM educator_reviews
    ORDER BY review_id DESC
    LIMIT 1
""")

print(cursor.fetchone())

connection.close()
