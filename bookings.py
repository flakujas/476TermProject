import sqlite3
import database
from datetime import datetime #to calculate total amount for booking

class Bookings:
    #find cars matching location and are available
    def search_cars(location: str, start_date: str, end_date: str, max_price: float = None):
        conn = database.get_connection()
        cursor = conn.cursor()

        #select cars matching the location
        query = '''
        SELECT car_id, owner_id, make, model, year, mileage, daily_rate, pickup_location
        FROM Cars
        WHERE pickup_location LIKE ?
        AND car_id NOT IN(
            SELECT car_id FROM Bookings
            WHERE status != "Cancelled"
            AND start_date <= ? AND end_date >= ?) '''

        parameters = [f"%{location}%", end_date, start_date]

        #adjust results based on max price if one was specified
        if max_price is not None and max_price > 0:
            query += " AND daily_rate <= ?"
            parameters.append(max_price)

        cursor.execute(query, parameters)
        cars = cursor.fetchall()
        conn.close()
        return cars

    #create a new booking depending on parameters, save booking
    def create_booking(car_id: int, renter_id: int, start_date: str, end_date: str)->bool:
        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            #fetch daily rate for car from database
            cursor.execute("SELECT daily_rate FROM Cars WHERE car_id = ?", (car_id,))
            car_row = cursor.fetchone()

            if not car_row:
                print("Car not found")
                return False

            daily_rate = car_row[0]

            #calculate the total number of days being booked
            d1 = datetime.strptime(start_date, "%Y-%m-%d")
            d2 = datetime.strptime(end_date, "%Y-%m-%d")
            number_of_days = (d2 - d1).days

            if number_of_days <= 0:
                print("Error: End date must be after start date")
                return False       

            #calculate total
            total_price = number_of_days * daily_rate

            #check for final booking date overlaps
            cursor.execute('''
                SELECT COUNT(*) FROM Bookings
                WHERE car_id = ?
                AND status = "Booked"
                AND start_date <= ? AND end_date >= ? ''',
                (car_id, end_date, start_date))

            #conflict is detected if conflicts are more than 0
            if cursor.fetchone()[0] > 0:
                return False 

            #if no conflict, insert booking into database
            cursor.execute('''
                INSERT INTO Bookings(car_id, renter_id, start_date, end_date, total, status)
                VALUES (?, ?, ?, ?, ?, "Booked") ''',
                (car_id, renter_id, start_date, end_date, total_price))

            #update car's status to booked
            cursor.execute('''
                UPDATE Cars
                SET status = "Booked"
                WHERE car_id = ?''',
                (car_id,))

            booking_id = cursor.lastrowid
            conn.commit()
            print(f"Successfully rented car for ${total_price:.2f}")
            return booking_id, total_price, renter_id
        
        except sqlite3.Error as e:
            print(f"Booking Error: {e}")
            return None
        finally:
            conn.close()

    
    @staticmethod
    def check_availability(car_id: int, check_date: str) -> bool:
        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            #check date is the same at both beginnin and end because availability is checked per day
            cursor.execute('''
                SELECT COUNT(*)
                FROM Bookings
                WHERE car_id = ?
                    AND status != "Cancelled"
                    AND start_date <= ?
                    AND end_date >= ?
                    ''', (car_id, check_date, check_date))

            count = cursor.fetchone()[0]
            return count > 0
        finally:
            conn.close()