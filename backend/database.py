
import sqlite3
from pathlib import Path


# Database location
base_folder = Path(__file__).resolve().parent.parent
DATABASE_PATH = base_folder / "database.db"


# Create database connection
def get_db_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    # Return database rows like dictionaries
    connection.row_factory = sqlite3.Row

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Create database tables
def init_db():

    connection = get_db_connection()

    connection.executescript("""

        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT NOT NULL UNIQUE,

            email TEXT NOT NULL UNIQUE,

            password_hash TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        );


        CREATE TABLE IF NOT EXISTS documents (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            filename TEXT NOT NULL,

            filepath TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            UNIQUE(user_id, filename)

        );


        CREATE TABLE IF NOT EXISTS conversations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            title TEXT DEFAULT 'New Conversation',

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE

        );


        CREATE TABLE IF NOT EXISTS messages (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            conversation_id INTEGER NOT NULL,

            role TEXT NOT NULL
                CHECK(role IN ('user', 'assistant')),

            content TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE

        );


        CREATE INDEX IF NOT EXISTS idx_documents_user
        ON documents(user_id);


        CREATE INDEX IF NOT EXISTS idx_conversations_user
        ON conversations(user_id);


        CREATE INDEX IF NOT EXISTS idx_messages_conversation
        ON messages(conversation_id);

    """)

    connection.commit()

    connection.close()

    print("Database and tables created successfully.")


if __name__ == "__main__":

    init_db()
