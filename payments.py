import database
import car_watchlist
from abc import ABC, abstractmethod

#Payment structure 
#Interface
class Payment(ABC):
    @abstractmethod
    def process_payment(self, booking_id: int,renter_id: int, owner_id: int, amount: float) -> bool:
        pass

#Real Object
class RealPayment(Payment):
    def process_payment(self, booking_id: int, renter_id: int, owner_id: int, amount: float) -> bool:
        print("Connecting to bank...")
        print(f"Successfully charged ${amount:.2f}")
        return True

#Proxy Object
class ProxyPayment(Payment):
    def __init__(self):
        self.real_gateway = None

    def check_secure(self, renter_id: int, amount: float) -> bool:
        print("Proxy: Running security checks for payment..")
        if amount <= 0:
            print("Security Check Failed: Invalid Payment Amount")
            return False
        print("Security Checks Passed")
        return True

    def process_payment(self, booking_id: int, renter_id: int, owner_id: int, amount: float) -> bool:
        if not self.check_secure(renter_id, amount):
            return False
        if self.real_gateway is None:
            self.real_gateway = RealPayment()

        success = self.real_gateway.process_payment(booking_id, renter_id, owner_id, amount)

        if success:
            self.update_balance(booking_id, renter_id, owner_id, amount)
            self.send_notification(renter_id, owner_id, amount)
            return True

    def update_balance(self, booking_id, renter_id, owner_id, amount):
        PaymentDBUpdates.process_payment_db(booking_id, renter_id, owner_id, amount)
        print(f"Database balances updated: Renter: {renter_id} charged ${amount}, Owner {owner_id} credited ${amount}")
    
    def send_notification(self, renter_id, owner_id, amount):
        #send notification to the renter 
        car_watchlist.WatchDBUpdates.add_notification_db(
            user_id = renter_id,
            notification_type = "Payment",
            title = "Payment Succeeded",
            message = f"Successfully paid ${amount:.2f} to book a car."
        )

        #send notification to car owner
        car_watchlist.WatchDBUpdates.add_notification_db(
            user_id = owner_id,
            notification_type = "Payment",
            title = "Payment Received",
            message = f"Successfully received a payment of ${amount:.2f} to book your car."
        )

#database update class
class PaymentDBUpdates:
    @staticmethod
    def process_payment_db(booking_id: int, renter_id: int, owner_id: int, amount: float) -> bool:
        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            #insert record into the payments table
            cursor.execute('''
                INSERT INTO Payments(booking_id, payer_id, payee_id, amount, status)
                VALUES (?, ?, ?, ?, "Complete")
                ''', (booking_id, renter_id, owner_id, amount))

            #update owner's accounts balances
            cursor.execute('''
            UPDATE Users
            SET account_balance = account_balance + ?
            WHERE user_id = ? 
            ''', (amount, owner_id))

            #update renter's account balance
            cursor.execute('''
            UPDATE Users
            SET account_balance = account_balance - ?
            WHERE user_id = ? 
            ''', (amount, renter_id))

            conn.commit()
            return True

        finally:
            conn.close()
