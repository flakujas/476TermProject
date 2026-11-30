import database
from abc import ABC, abstractmethod
from typing import List, Optional #for list and not necessary inclusion of float in the observer


#watchlist & notifications using observer pattern
#Subject
class Subject(ABC):
    @abstractmethod
    #optional float so that you don't have to include a max price
    def add_observer(self, observer: Observer, user_id: int, max_price: Optional[float] = None):
        pass

    @abstractmethod
    def remove_observer(self, observer: Observer, user_id: int):
        pass

    @abstractmethod
    def notify_observers(self, message: str):
        pass

#Observer to notify changes in WatchedCar status
class Observer(ABC):
    @abstractmethod
    def update(self, car_id: int, message: str):
        pass

#Concrete Subject
class WatchedCar(Subject):
    def __init__(self, car_id: int, current_price: float, is_available: bool):
        self.car_id = car_id
        self.current_price = current_price
        self.is_available = is_available
        self.observers: List[Observer] = []
        self.message = ""

    #make a new observer with the specified parameters and add it to database if it isn't a duplicate
    def add_observer(self, observer: Observer, user_id: int, max_price: Optional[float] = None):
        WatchDBUpdates.add_to_watchlist_db(user_id, self.car_id, max_price)
        if observer not in self.observers:
            self.observers.append(observer)
            print(f"Renter successfully following car {self.car_id}")

    #remove an observer from the database 
    def remove_observer(self, observer: Observer, user_id):
        if observer in self.observers:
            self.observers.remove(observer)
        WatchDBUpdates.remove_from_watchlist_db(user_id, self.car_id)
        print(f"Renter stopped following car {self.car_id}")

    #update the notification message
    def notify_observers(self, message: str):
        for observer in self.observers:
            observer.update(self.car_id, message)

    #change price when the price is updated, if it fits the observer's parameters, generate a notification
    def update_price(self, new_price: float):
        if new_price < self.current_price:
            lower_amount = self.current_price - new_price
            message = f"Price dropped by ${lower_amount:.2f}. New daily rate: ${new_price:.2f}"
            self.current_price = new_price
            self.notify_observers(message)
        else:
            self.current_price = new_price

    #update availability, if a car becomes available, send a notificaiton message
    def update_availability(self, available: bool):
        if not self.is_available and available:
            message = "The car you are watching is now available!"
            self.is_available = available
            self.notify_observers(message)
        else:
            self.is_available = available

#ConcreteObserver
class NotificationDisplay(Observer):
    def __init__(self, user_id: int, renter_email: str):
        self.user_id = user_id
        self.renter_email = renter_email

    #update the notification text
    def update(self, car_id: int, message: str):
        print(f"\n Notification for {self.renter_email}")
        print(f"Alert regarding Car #{car_id}: {message}\n")
        WatchDBUpdates.add_notification_db(
            user_id = self.user_id,
            notification_type = "Watchlist Alert", 
            title = f"Update on Car {car_id}", 
            message = message)

#database update class
class WatchDBUpdates:
    #adds a car to the user's watchlist (db update)
    @staticmethod
    def add_to_watchlist_db (user_id: int, car_id: int, max_price: float = None):
        #establish the database
        conn = database.get_connection()
        cursor = conn.cursor()

       #attempt the database update
       #or ignore because notifications were sending multiple duplicates
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO Watchlist (user_id, car_id, max_price, now_available)
                VALUES (?, ?, ?, 1)''',
                (user_id, car_id, max_price))
            conn.commit()
        finally:
            conn.close()

    #removes a car from user's watchlist (db update)
    @staticmethod
    def remove_from_watchlist_db(user_id: int, car_id: int):
        #establish the database
        conn = database.get_connection()
        cursor = conn.cursor()

        #attempt the database deletion
        try:
            cursor.execute('''
                DELETE FROM Watchlist WHERE user_id = ? AND car_id = ?
                ''', (user_id, car_id))
            conn.commit()
        finally:
            conn.close()

    #add notification to user's account (db update)
    @staticmethod
    def add_notification_db(user_id: int, notification_type: str, title: str, message: str):
        #establish the database
        conn = database.get_connection()
        cursor = conn.cursor()
        
       #attempt the database update
        try:
            cursor.execute('''
                INSERT INTO Notifications (user_id, type, title, message_content)
                VALUES (?, ?, ?, ?)''',
                (user_id, notification_type, title, message))
            conn.commit()
        finally:
            conn.close()

    #retrieve all user's with an active watchlist on a car
    @staticmethod
    def get_observers_for_car(car_id: int):
        #establish the database
        conn = database.get_connection()
        cursor = conn.cursor()
        
       #retrieve records associated with the car (requires a table join for matching user_ids)
       #select distinct because the notifications were sending multiple at once
        try:
            cursor.execute('''
                SELECT DISTINCT u.user_id, u.email
                FROM Watchlist w
                JOIN Users u ON w.user_id = u.user_id
                WHERE w.car_id = ? 
                ''', (car_id,))
            #save all the resulting records (user_id, user_emails)
            rows = cursor.fetchall()
            return rows
        finally:
            conn.close()

    #return all notifications that a user has in db
    @staticmethod
    def get_notifications_for_user(user_id: int):
        conn = database.get_connection()
        cursor = conn.cursor()

        #database query
        try:
            cursor.execute('''
            SELECT notification_id, type, title, message_content
            FROM Notifications
            WHERE user_id = ?
            ORDER BY notification_id DESC 
            ''', (user_id,))
            return cursor.fetchall()
        finally:
            conn.close()

