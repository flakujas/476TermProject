import database
import car_watchlist
import user_auth
import payments
import messages
import rental_cars
import bookings

#Mediator class to facilitate communication between interface element
class DriveShareMediator:
    def __init__(self):
        #instantiate the user's session
        self.session = user_auth.UserSession()
        #instantiate the payment system
        self.payment_processor = payments.ProxyPayment()

    #coordinate new user creation
    def handle_user_creation(self, first_name, last_name, email, password, phone_number, security_answers_list):
        try:
            user_auth.create_user(first_name, last_name, email, password, phone_number, security_answers_list)
            print("Mediator: User created successfully")
            return True
        except Exception as e:
            print(f"Mediator: Failed to create new user: {e}")
            return False
    
    #coordinates login authentication and session info
    def handle_login(self, email: str, password: str) -> bool:
        #login authentication
        success = self.session.authenticate_login(email, password)
        #if successful login, save load interface for logged in user
        if success:
            print("Login successful")
            return True
        else:
            print("Login Failed")
            return False

    #coordinate logut
    def handle_logout(self):
        self.session.logout()

    #coordinate security questions lookup
    def handle_security_questions(self, email: str):
        try:
            questions = user_auth.ForgotPasswordProcess.get_users_security_questions(email)
            return questions
        except Exception as e:
            print(f"Mediator: Failed to fetch security questions: {e}")
            return None

    #coordinate forgot password verification
    def handle_forgot_password(self, email: str, user_answers: dict, new_password: str) -> bool:
        try:
            success = user_auth.ForgotPasswordProcess.ForgotPassword(email, user_answers, new_password)
            if success:
                print("Mediator: Password reset successfully.")
                return True
            else:
                print("Mediator: Password could not be reset.")
                return False
        except Exception as e:
            print(f"Mediator: Failure during password reset: {e}")
            return False


    #coordinates car creation and db updates
    def handle_car_creation(self, car_builder, owner_id: int):
        try:
            #use builder to make the correct car
            car_builder.set_owner_id(owner_id)
            car = car_builder.build()

            #save car to database
            rental_cars.CarDB.add_car_to_db(car)
            print("Mediator: Car added to user profile")
            return True

        except Exception as e:
            print(f"Mediator: Car unable to be added {e}")
            return False

    #update car details in database
    def handle_update_car(self, car_id, make, model, year, mileage, daily_rate, location):
        try:
            new_price = float(daily_rate)
            new_is_available = True
            #fetch existing car details
            old_car = rental_cars.CarDB.get_cars_by_id(car_id)
            if old_car:
                old_price = float(old_car[6])
                old_status = str(old_car[8]).lower()
                is_available = old_status == "available"
            else:
                old_price = float(new_price)
                old_is_available = True

            #update car in database
            success = rental_cars.CarDB.update_car_in_db(
                    car_id = car_id,
                    make = make,
                    model = model,
                    year = int(year),
                    mileage = int(mileage),
                    daily_rate = new_price,
                    pickup_location = location
                )

            #if update succee
            #you can now trigger the observer for status change
            if success:
                self.handle_car_status_change(
                    car_id = car_id,
                    current_price = old_price,
                    new_price = new_price,
                    is_available = new_is_available
                )
            return success

        except Exception as e:
            print(f"Mediator: error updating car {e}")
            return False
    
    #coordinate car deletion
    def handle_car_deletion(self, car_id):
        try:
            return rental_cars.CarDB.remove_car_to_db(car_id)
        except Exception as e:
            print(f"Mediator: Error Deleting Car {e}")
            return False

    #check availability on the selected days
    def handle_check_car_availability(self, car_id: int, check_date: str) -> bool:
        try:
            is_booked = bookings.Bookings.check_availability(car_id, check_date)
            #not is booked because we want available/not available
            return not is_booked
        except Exception as e:
            print(f"Mediator: Error checking car availability: {e}")
            return False
   
    #coordinate view car's for user
    def handle_user_cars(self):
        if not self.session or not self.session.user_id:
            print("Mediator: No user currently logged in")
            return []

        try:
            return rental_cars.CarDB.view_cars_by_owner(self.session.user_id)

        except Exception as e:
            print(f"Mediator: Error retrieving user's cars {e}")

    #get a car's owner because notificatiosn were sending to the same person
    def get_onwer_id(self, car_id: int):
        car = rental_cars.CarDB.get_cars_by_id(car_id)
        return car[1] if car else None
    
    #coordinate car searching
    def handle_car_search(self, location: str, start_date: str, end_date: str, max_price: float = None):
        try:
            return bookings.Bookings.search_cars(location, start_date, end_date, max_price)

        except Exception as e:
            print(f"Mediator: Search Car Error: {e}")
            return []

    #coordinate booking a car
    def handle_car_booking(self, car_id: int, start_date: str, end_date: str) -> bool:
        #must be logged in to book a car
        if not self.session.user_id:
            return None, None, None

        #pull renter id to send to booking function
        renter_id = self.session.user_id
        return bookings.Bookings.create_booking(car_id, renter_id, start_date, end_date)   

    #coordinate payment process
    def handle_booking_checkout(self, booking_id: int, owner_id: int, amount: float) -> bool:
        #if no user session is registered, no user is signed in
        if not self.session.user_id:
            print("Mediator: No user logged in, payments must be completed using a user account")
            return False
        
        renter_id = self.session.user_id

        #attempt payment 
        payment_result = self.payment_processor.process_payment(booking_id, renter_id, owner_id, amount)
        #depending on the result, print out result
        if payment_result:
            print("Mediator: Checkout complete")
            return True
        else:
            print("Mediator: checkout failed")
            return False

    #coordinate adding car to watchlist
    def handle_add_to_watchlist(self, car_id: int) -> bool:
        #can't add car to watchlist without being signed in
        if not self.session.user_id:
            return False
        user_id = self.session.user_id

        #update database with new car to watch
        try:
            car_watchlist.WatchDBUpdates.add_to_watchlist_db(user_id, car_id)
            return True
        except Exception as e:
            print(f"Mediator: Error adding car to watchlist: {e}")
            return False

    #coordinate getting all notifications
    def handle_get_notifications(self):
        if not self.session.user_id:
            return[]
        return car_watchlist.WatchDBUpdates.get_notifications_for_user(self.session.user_id)
    
    #coordinate notification when car status changes
    def handle_car_status_change(self, car_id: int, current_price: float, new_price: float, is_available: bool):
        #create a new watched car
        watched_car = car_watchlist.WatchedCar(car_id = car_id, current_price = current_price, is_available = is_available)

        #fetch all observers from the database
        db_watchers = car_watchlist.WatchDBUpdates.get_observers_for_car(car_id)

        #print(f"DEBUG: found {len(db_watchers)} for this car")

        #add watchers
        for user_id, email in db_watchers:
            observer = car_watchlist.NotificationDisplay(user_id = user_id, renter_email = email)
            watched_car.add_observer(observer, user_id)    

        #update prices and availablity
        if new_price != current_price:
            watched_car.update_price(new_price)
        watched_car.update_availability(is_available)

    #send message for currently logged user
    def handle_send_message(self, receiver_id: int, content: str) -> bool:
        #messages must have a sender
        if not self.session.user_id:
            print("Mediator: No user logged in, messages must be sent using a user account")
            return False

        sender_id = self.session.user_id

        #send message, print the result
        try: 
            messages.Messages.send_message(sender_id, receiver_id, content)
            print("Mediator: Message sent successfully")
            return True
        except Exception as e:
            print(f"Mediator: Failed to send message: {e}")
            return False

    #retrieve chat history for two users
    def handle_get_conversation(self, other_user_id: int):
        #message history must be used by someone logged in
        if not self.session.user_id:
            print("Mediator: No user logged in, messages must be viewed using a user account")
            return False

        #mediator retrieve message history
        user_id = self.session.user_id
        return messages.Messages.get_conversation(user_id, other_user_id)

    #return unread message count for the logged in user
    def handle_unread_message_count(self) -> int:
        #if not logged in, no new messages
        if not self.session.user_id:
            return 0

        return messages.Messages.unread_count(self.session.user_id)
