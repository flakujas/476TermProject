import sqlite3
import database

#class to handle messages
class Messages:
    #add a new message to the db
    @staticmethod
    def send_message(sender_id, receiver_id, content):
        conn = database.get_connection()
        #attempt the insertion
        try:
            conn.execute('''
            INSERT INTO Messages (sender_id, receiver_id, message_content)
            VALUES (?, ?, ?)
            ''', (sender_id, receiver_id, content))
            conn.commit()
        finally:
            conn.close()

    #retrieve the chat history between 2 users
    @staticmethod
    def get_conversation(user_id1, user_id2):
        conn = database.get_connection()
        cursor = conn.cursor()
        #retrieve the messages (requires a join both where recceiver and sender are interchanged)
        try:
            cursor.execute('''
            SELECT message_id, sender_id, receiver_id, message_content, timestamp, is_read
            FROM Messages
            WHERE (sender_id = ? AND receiver_id = ?)
            OR (sender_id = ? AND receiver_id = ?)
            ORDER BY timestamp
            ''', (user_id1, user_id2, user_id2, user_id1))
            return cursor.fetchall()
        finally:
            conn.close()

    #retrieve the total count of unread messages per user
    @staticmethod
    def unread_count(user_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        #retrieve the count of unreads
        try:
            cursor.execute('''
            SELECT COUNT(*)
            FROM Messages
            WHERE receiver_id = ? AND is_read = 0
            ''', (user_id,))
            return cursor.fetchone()[0]
        finally:
            conn.close()