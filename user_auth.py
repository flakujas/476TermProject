import sqlite3
import database
from abc import ABC, abstractmethod

#display security questions (for displaying in a dropdown)
def view_security_questions():
    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT question_id, question_text FROM Security_Questions")
    questions = cursor.fetchall()

    conn.close()
    return questions

#create a new user and security questions
def create_user(first_name, last_name, email, password, phone_number, security_answers_list):
    conn = database.get_connection()
    cursor = conn.cursor()

    #attempt to insert the new user into the table
    try:
        cursor.execute('''
            INSERT INTO Users(first_name, last_name, email, password, phone_number, account_balance)
            VALUES(?, ?, ?, ?, ?, ?)
            ''', (first_name, last_name, email, password, phone_number, 0.00))

        #pull the user id of the person you just made
        user_id = cursor.lastrowid

        #insert security answers to table
        insert_answers = [(user_id, q_id, answer) for q_id, answer in security_answers_list]
        cursor.executemany(
            """
            INSERT INTO Security_Answers (user_id, question_id, answer)
            VALUES (?, ?, ?)
            """,
            insert_answers,
        )
        conn.commit()
        print("User created successfully")

    #if there is an error, print a message and undo uncommitted updates
    except sqlite3.IntegrityError:
        print("Error: an account with this email already exists!")
        conn.rollback()

    #after insertion, close database
    finally:
        conn.close()

#User Session with Singleton Pattern
class UserSession:
    #set singleton instance to none
    _instance = None

    #confirm singleton instance is none, if so, make a new instance
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(UserSession, cls).__new__(cls)
            cls._instance.clear_session()
        return cls._instance

    #on login, create a new session
    def login(self, user_id, email):
        self.user_id = user_id
        self.email = email
        print(f"User {email} logged in successfully to Session 1")

    #reset the session
    def clear_session(self):
        self.user_id = None
        self.email = None

    #authenticate user by comparing password/email to database
    def authenticate_login(self, emailIn, passwordIn):
        conn = database.get_connection()
        cursor = conn.cursor()

        #find the user through the email
        cursor.execute(
            "SELECT user_id, email, password FROM Users WHERE email = ?",
            (emailIn,),
        )

        #save the user information to use later
        user_record = cursor.fetchone()
        conn.close()

        #no user was found
        if user_record is None:
            print("Authentication failed: Email not found")
        else:
            #separate the record you pulled into its part
            user_id, email, password = user_record

            #if the password that was entered matches the password from the db, authenticate and create new session
            if password == passwordIn:
                session = UserSession()
                session.login(user_id, email)
                return True
            #otherwise, the passwords did not match
            else:
                print("Authentication failed: Incorrect password")
                return False

    #handle logout by just clearing the session
    def logout(self):
        self.clear_session()
        print("User logged out successfully")

#forgot password using chain of responsibility
#saves info needed to complete forgot password sequence & reset password
class UserInfo:
    def __init__(self, user_id, user_answers, new_password):
        self.user_id = user_id
        self.user_answers = user_answers
        self.new_password = new_password

#Abstract Handler
class SecurityHandler(ABC):
    def __init__(self):
        self.nextHandler = None

    def setNextHandler(self, handler):
        self.nextHandler = handler
        return handler

    @abstractmethod
    def handleRequest(self, context: UserInfo) -> bool:
        if self.nextHandler:
            return self.nextHandler.handleRequest(context)
        return True

#Concrete Handler to compare the question
class SecurityQuestionHandler(SecurityHandler):
    def __init__(self, question_id):
        super().__init__()
        self.question_id = question_id

    #compare the answer in db to the provided answer
    def handleRequest(self, context: UserInfo) -> bool:
        conn = database.get_connection()
        cursor = conn.cursor()

        #retrieve the answer for the user/question
        cursor.execute('''
        SELECT answer FROM Security_Answers
        WHERE user_id = ? and question_id = ?
        ''', (context.user_id, self.question_id))

        user_record = cursor.fetchone()
        provided_answer = context.user_answers.get(self.question_id, "")
        conn.close()

        #if an associated user record is not found
        if not user_record:
            print(f"Security questions were not found.")
            return False

        correct_answer = user_record[0]

        #compare the answers (case sensitive)
        if provided_answer == correct_answer:
            print("Question was answered correctly. Proceed to make new password")
            return super().handleRequest(context)
        else:
            print("Answer incorrect.")
            return False

#Concrete Handler to reset password after successful verification
class PasswordResetHandler(SecurityHandler):
    def handleRequest(self, context: UserInfo) -> bool:
        conn = database.get_connection()
        cursor = conn.cursor()

        #attempt the new password
        try:
            cursor.execute('''
            UPDATE Users 
            SET password = ?
            WHERE user_id = ?
            ''', (context.new_password, context.user_id))
            conn.commit()
            print("Password has been reset!")
            return True
        #if the update is unsuccessful, undo uncommitted changes
        except Exception as e:
            print(f"Error during password update {e}")
            conn.rollback()
            return False
        #close database after update
        finally:
            conn.close()

class ForgotPasswordProcess:
    #initiator for the forgot password process
    @staticmethod
    def ForgotPassword(email, user_answers, new_password):
        conn = database.get_connection()
        cursor = conn.cursor()

        #pull the user id from the email
        cursor.execute("SELECT user_id FROM Users WHERE email = ?", (email,))
        user_record = cursor.fetchone()

        if not user_record:
            print("Email was not found.")
            conn.close()
            return False

        user_id = user_record[0]

        #pull the 3 security questions for the user
        cursor.execute("SELECT question_id FROM Security_Answers WHERE user_id = ?", (user_id,))
        questions = cursor.fetchall()
        conn.close()

        if len(questions) < 3:
            print("User does not have 3 security questions")
            return False

        #Construct the chain of responsibility handlers
        handler1 = SecurityQuestionHandler(questions[0][0])
        handler2 = SecurityQuestionHandler(questions[1][0])
        handler3 = SecurityQuestionHandler(questions[2][0])
        resetHandler = PasswordResetHandler()

        #set the next handlers
        handler1.setNextHandler(handler2).setNextHandler(handler3).setNextHandler(resetHandler)

        context = UserInfo(user_id, user_answers, new_password)

        print("Security verification begun")

        success = handler1.handleRequest(context)
        return success

    #GUI helper to fetch security questions for a user by their email
    def get_users_security_questions(email):
        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT user_id FROM Users WHERE email = ?", (email,))
        user_record = cursor.fetchone()

        if not user_record:
            conn.close()
            return None

        user_id = user_record[0]

        #retrieve question ids and text (join question and answer table)
        cursor.execute('''
        SELECT sa.question_id, sq.question_text
        FROM Security_Answers sa
        JOIN Security_Questions sq ON sa.question_id = sq.question_id
        WHERE sa.user_id = ?
        ''', (user_id,))

        questions = cursor.fetchall()
        conn.close()

        return questions

    