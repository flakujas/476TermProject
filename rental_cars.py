import sqlite3
import database
from abc import ABC, abstractmethod

#product class for builder pattern
class CarListing:
    def __init__(self):
        self.owner_id = None
        self.make = ""
        self.model = ""
        self.year = ""
        self.mileage = ""
        self.daily_rate = ""
        self.pickup_location = ""

    def view_Car(self):
        print("Car Config:") 
        print(f"Owner ID: {self.owner_id}")
        print(f"\nMake: {self.make} \nModel: {self.model} \nYear: {self.year}  \nMileage: {self.mileage}")
        print(f"\nRate: {self.daily_rate} \nLocation: {self.pickup_location}")

#builder class
class Builder(ABC):
    @abstractmethod
    def set_owner_id(self, owner_id):
        pass
    
    @abstractmethod
    def set_Make(self, make):
        pass

    @abstractmethod
    def set_Model(self, model):
        pass
    
    @abstractmethod
    def set_Year(self, year):
        pass
    
    @abstractmethod
    def set_Mileage(self, mileage):
        pass
    
    @abstractmethod
    def set_Daily_Rate(self, daily_rate):
        pass
    
    @abstractmethod
    def set_Location(self, location):
        pass
    
    @abstractmethod
    def build(self) -> CarListing:
        pass

#Concrete Builder
class RentalBuilder(Builder):
    def __init__(self):
        self.car = CarListing()
    
    def set_owner_id(self, owner_id):
        self.car.owner_id = owner_id
        return self
    
    def set_Make(self, make):
        self.car.make = make
        return self
    
    def set_Model(self, model):
        self.car.model = model
        return self
    
    def set_Year(self, year):
        self.car.year = year
        return self
    
    def set_Mileage(self, mileage):
        self.car.mileage = mileage
        return self
    
    def set_Daily_Rate(self, daily_rate):
        self.car.daily_rate = daily_rate
        return self
    
    def set_Location(self, location):
        self.car.pickup_location = location
        return self

    #validate that at least owner, make, model, and daily rate are added
    def build(self) -> CarListing:
        if not self.car.owner_id:
            raise ValueError("An owner must be associated with a new rental listing")
        if not self.car.make or not self.car.model:
            raise ValueError("A car must have a make and model")
        if not self.car.daily_rate:
            raise ValueError("Please include a daily rate")
        return self.car
    
class CarDB:
    #add a car to the database after it has been built
    def add_car_to_db(car: CarListing, database_name = "driveshare.db"):
        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO Cars(owner_id, make, model, year, mileage, daily_rate, pickup_location, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (car.owner_id, car.make, car.model, car.year, car.mileage, car.daily_rate, car.pickup_location, "Available"))

            conn.commit()
            print("Success: Car listing saved to the database!")
            return True
        
        except sqlite3.Error as e:
            print(f"Database Error: {e}")

        finally:
            conn.close()

    #remove a car to the database after it has been built
    def remove_car_to_db(car_id, database_name = "driveshare.db"):
        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM Cars WHERE car_id = ?", (car_id,))
            conn.commit()
            print("Success: Car listing removed from the database!")
            return True
        
        except sqlite3.Error as e:
            print(f"Database Error, can't delete car: {e}")

        finally:
            conn.close()

    #update a car in th database
    def update_car_in_db(car_id, make, model, year, mileage, daily_rate, pickup_location, database_name = "driveshare.db"):
        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE Cars
                SET make = ?, model = ?, year = ?, mileage = ?, daily_rate = ?, pickup_location = ?
                WHERE car_id = ? ''',
                (make, model, year, mileage, daily_rate, pickup_location, car_id))
            conn.commit()
            return True
        
        except sqlite3.Error as e:
            print(f"Database Error updating car: {e}")

        finally:
            conn.close()

    #pull user's cars in the database
    def view_cars_by_owner(owner_id: int):
        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                SELECT car_id, make, model, year, mileage, daily_rate, pickup_location, status
                FROM Cars
                WHERE owner_id = ? ''',
                (owner_id,))

            cars = cursor.fetchall()
            return cars

        except sqlite3.Error as e:
            print(f"Error fetching owner's cars: {e}")
            return []
        
        finally:
            conn.close()

    #pull user's cars in the database
    def get_cars_by_id(car_id: int):
        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                SELECT car_id, owner_id, make, model, year, mileage, daily_rate, pickup_location, status
                FROM Cars
                WHERE car_id = ? ''',
                (car_id,))

            cars = cursor.fetchone()
            return cars

        except sqlite3.Error as e:
            print(f"Error fetching that car: {e}")
            return []
        
        finally:
            conn.close()