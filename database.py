import sqlite3

DATABASE_NAME = "tickets.db"


def create_database():
	connection = sqlite3.connect(DATABASE_NAME)
	connection.execute("PRAGMA foreign_keys = ON")

	connection.execute("""
		CREATE TABLE IF NOT EXISTS users (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			name TEXT NOT NULL,
			email TEXT NOT NULL UNIQUE,
			password_hash TEXT NOT NULL,
			created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
		)
	""")

	connection.execute("""
		CREATE TABLE IF NOT EXISTS tickets (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			employee_name TEXT NOT NULL,
			email TEXT NOT NULL,
			category TEXT NOT NULL,
			priority TEXT NOT NULL,
			description TEXT NOT NULL,
			status TEXT DEFAULT 'Open'
		)
	""")

	# Add user role if it does not already exist
	user_columns = [
		column[1]
		for column in connection.execute(
			"PRAGMA table_info(users)"
		).fetchall()
	]

	if "role" not in user_columns:
		connection.execute("""
			ALTER TABLE users
			ADD COLUMN role TEXT DEFAULT 'user'
		""")

	# Add ticket ownership if it does not already exist
	ticket_columns = [
		column[1]
		for column in connection.execute(
			"PRAGMA table_info(tickets)"
		).fetchall()
	]

	new_columns = {
		"user_id": "INTEGER REFERENCES users(id)",
		"resolution_note": "TEXT",
		"resolved_by": "TEXT",
		"resolved_at": "TIMESTAMP",
		"verification_status": "TEXT DEFAULT 'Pending'",
		"user_feedback": "TEXT"
	}

	for column_name, column_type in new_columns.items():
		if column_name not in ticket_columns:
			connection.execute(
				f"ALTER TABLE tickets ADD COLUMN {column_name} {column_type}"
			)

	connection.commit()
	connection.close()

	print("Database updated successfully!")


if __name__ == "__main__":
	create_database()
