#databse is created in sqlite so no additional steps are required to run
import sqlite3

database_name = "driveshare.db"

#helper to get the database connection in other files
def get_connection():
    conn = sqlite3.connect(database_name)
    #turn on functionality for foreign keys
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def setup_database():
    #open database for table creation, create if not exists
    conn = get_connection()
    cursor = conn.cursor()

    #create tables

    #Create table for users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT,
            last_name TEXT,
            email TEXT NOT NULL,
            password TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            account_balance DOUBLE NOT NULL
        );
    ''')

    #create table for the user security questions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Security_Questions (
            question_id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_text TEXT NOT NULL
        );
    ''')

    #table for user security answers
    #on delete cascade to delete these answers when a user is deleted
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Security_Answers (
            user_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            answer TEXT NOT NULL,
            PRIMARY KEY(user_id, question_id),
            FOREIGN KEY(user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY(question_id) REFERENCES Security_Questions(question_id)
        );
    ''')

    #table for cars
    #on delete cascade to delete cars associated with user when user is deleted
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Cars (
            car_id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            mileage INTEGER NOT NULL,
            daily_rate DOUBLE NOT NULL,
            pickup_location TEXT NOT NULL,
            status TEXT DEFAULT "Available",
            FOREIGN KEY(owner_id) REFERENCES Users(user_id) ON DELETE CASCADE
        );
    ''')

    #table for bookings
    #when user is deleted, delete any pending rentals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            renter_id INTEGER NOT NULL,
            car_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            total DOUBLE NOT NULL,
            status TEXT DEFAULT "Pending",
            FOREIGN KEY (renter_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (car_id) REFERENCES Cars(car_id) ON DELETE CASCADE
        );
    ''')

    #table for payments
    #when user is deleted, delete any existing bookings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL,
            payer_id INTEGER NOT NULL,
            payee_id INTEGER NOT NULL,
            amount DOUBLE NOT NULL,
            status TEXT DEFAULT "Complete",
            FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id) ON DELETE CASCADE,
            FOREIGN KEY (payer_id) REFERENCES Users(user_id),
            FOREIGN KEY (payee_id) REFERENCES Users(user_id)
        );
    ''')

    #table for user watchlist
    #delete watchlist on user deletion
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Watchlist (
            watch_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            car_id INTEGER NOT NULL,
            max_price DOUBLE NOT NULL,
            now_available INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (car_id) REFERENCES Cars(car_id) ON DELETE CASCADE
        );
    ''')

    #table for messages
    #delete messages on user deletion
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            message_content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_read BOOLEAN DEFAULT 0,
            FOREIGN KEY (sender_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (receiver_id) REFERENCES Users(user_id) ON DELETE CASCADE
        );
    ''')

    #table for notifications
    #delete notifications on user delete
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Notifications (
            notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            message_content TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
        );
    ''') 

    #add premade security questios to table
    cursor.execute("SELECT COUNT(*) FROM Security_Questions")
    if cursor.fetchone()[0] == 0:
        preset_questions = [
            ("What is your mother's maiden name?",),
            ("What city were you born in?",),
            ("What was the name of your first pet?",),
            ("What was the name of the hospital you were born in?",),
            ("What was the street named where you grew up?",),
            ("What was the name of your favorite elementary school teacher?",),
            ("What was your high school mascot?",),
            ("What was the model of your first car?",),
            ("What was the first concert you attended?",), ]

        cursor.executemany( 
            """
                INSERT INTO Security_Questions (question_text)
                VALUES (?) 
            """,
            preset_questions 
        )

    #commit transaction
    conn.commit()
    conn.close()
