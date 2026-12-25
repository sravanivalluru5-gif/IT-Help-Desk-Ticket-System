import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

connection = sqlite3.connect("tickets.db")

print("\n===== RESET EXECUTIVE PASSWORD =====")

email = input("Executive Email: ").strip().lower()
new_password = input("Enter New Password: ")

if len(new_password) < 8:
	print("Password must contain at least 8 characters.")
else:
	user = connection.execute(
		"SELECT id, role FROM users WHERE email = ?",
		(email,)
	).fetchone()

	if user is None or user[1] != "admin":
		print("Executive account not found.")
	else:
		connection.execute("""
			UPDATE users
			SET password_hash = ?
			WHERE email = ?
		""", (generate_password_hash(new_password), email))

		connection.commit()
		print("Executive password updated successfully!")

connection.close()
