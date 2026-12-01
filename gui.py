
import tkinter as tk
import sqlite3
import database
import user_auth
from tkinter import ttk, messagebox
from mediator import DriveShareMediator
from rental_cars import RentalBuilder
from datetime import datetime

class DriveShareGUI:
    def __init__(self, root):
        self.root = root
        self.root.title ("DriveShare Car Rental")
        self.root.geometry("1920x1080")

        #instantiate mediator
        self.mediator = DriveShareMediator()

        #create notebook for a tabbed interface
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill = "both", expand = True)

        #create notebook tabs
        self.create_login_tab()
        self.create_car_tab()
        self.create_search_tab()
        self.create_payment_tab()
        self.create_notifications_tab()
        self.create_messages_tab()

    #--------------------------------------------------------------------TAB 1: LOGIN TAB-----------------------------------------------------------------------------------
    #==========================login tab design
    def create_login_tab(self):
        #setup tab name
        self.login_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.login_frame, text = "Login")

        #page label
        ttk.Label(self.login_frame, text="User Login", font=("Arial", 14, "bold")).pack(anchor = "w", padx = 10, pady=20)

        #email textbox
        ttk.Label(self.login_frame, text="Email:").pack(anchor = "w", padx = 30)
        self.email_entry = ttk.Entry(self.login_frame, width=40)
        self.email_entry.pack(anchor = "w", padx = 30, pady = 5)

        #password textbox
        ttk.Label(self.login_frame, text="Password:").pack(anchor = "w", padx = 30)
        self.pass_entry = ttk.Entry(self.login_frame, width=40, show = "*")
        self.pass_entry.pack(anchor = "w", padx = 30, pady = 5)

        #---login and logout on same line
        row1_frame = ttk.Frame(self.login_frame)
        row1_frame.pack(anchor = "w", padx = 30, pady = (15,5))
        #login button
        ttk.Button(row1_frame, text = "Login", command = self.click_login).pack(side = "left", padx = (0,10))
        #logout button
        ttk.Button(row1_frame, text = "Logout", command = self.click_logout).pack(side = "left", padx = (0,10))

        #---register and forgot on the next row
        row2_frame = ttk.Frame(self.login_frame)
        row2_frame.pack(anchor = "w", padx = 30, pady = (15,5))
        #button to register new user
        ttk.Button(row2_frame, text = "Or Register New Account", command = self.open_register_window).pack(side = "left", padx = (0,10))
        #forgot password button
        ttk.Button(row2_frame, text = "Forgot Password?", command = self.open_forgot_password_window).pack(side = "left")

        #status of user login 
        self.login_status = ttk.Label(self.login_frame, text = "Status: Not Logged In", foreground = "red")
        self.login_status.pack(anchor = "w", padx = 30, pady=10)

    #=====================login on click
    def click_login(self):
        email = self.email_entry.get()
        password = self.pass_entry.get()

        success = self.mediator.handle_login(email, password)

        #pull message box when login successful
        if success:
            user_id = self.mediator.session.user_id
            self.login_status.config(text = f"Status: Logged in as User #{user_id} ({email})", foreground = "green")
            #load cars currently attached to user_id
            self.refresh_my_cars_table()
            messagebox.showinfo("Success!", f"Logged in successfully. User ID: {user_id}")
        #pull error box when login fails
        else:
            self.login_status.config(text = "Status: Login Failed", foreground = "red")
            messagebox.showerror("Error", "Authentication failed, check email/password.")

    #======================logout user on click
    def click_logout(self):
        #mediator handles backend logout
        self.mediator.handle_logout()
        
        #delete the info in the entry boxes
        self.email_entry.delete(0, tk.END)
        self.pass_entry.delete(0, tk.END)
        
        #change status indicator back to original state
        self.login_status.config(text = "Status: Not Logged In", foreground = "red")
        messagebox.showinfo("Logged Out", "You have been successfully logged out.")

    #==============================create register window related to login
    def open_register_window(self):
        #setup for opening a separate window
        reg_window = tk.Toplevel(self.root)
        reg_window.title("Register New Account")
        reg_window.geometry("850x550")
        ttk.Label(reg_window, text = "Create Account", font = ("Arial", 14, "bold")).pack(pady = 20)

        #setup all text fields for looping
        fields = [
            ("First Name:", "reg_first"),
            ("Last Name:", "reg_last"),
            ("Email:", "reg_email"),
            ("Password:", "reg_pass"),
            ("Phone Number:", "reg_phone")
        ] 

        #initialize the array to store entry locations
        register_entries = {}

        #loop to create entry boxes and labels for each needed field
        for label, key in fields:
            f = ttk.Frame(reg_window)
            f.pack(fill = "x", padx = 30, pady = 5)
            ttk.Label(f, text = label, width = 15).pack(side = "left")
            show_value = "*" if key == "reg_pass" else ""
            entry = ttk.Entry(f, width = 30, show = show_value)
            entry.pack(padx = 5, side = "left", fill = "x", expand = True)
            register_entries[key] = entry

        #security questions
        ttk.Label(reg_window, text = "Security Questions (Choose 3)",  font = ("Arial", 14, "bold")).pack(anchor = "w", padx = 50, pady = 15)

        #view all questions
        available_questions = user_auth.view_security_questions()
        question_text = [q[1] for q in available_questions]
        question_map = {q[1]: q[0] for q in available_questions}

        #initialize lists for connecting answers and questions
        question_combos = []
        answer_entries = []

        #loop to setup security question entry boxes
        for i in range(3):
            security_frame = ttk.Frame(reg_window)
            security_frame.pack(fill = "x", padx = 30, pady = 5)

            ttk.Label(security_frame, text = f"Q{i+1}", width = 5).pack(side = "left")

            #setup dropdowns to select security questions
            combo = ttk.Combobox(security_frame, values = question_text, width = 55, state = "readonly")
            combo.pack(side = "left", padx = 5)

            #select the correct item from the dropdown
            if question_text:
                combo.current(i % len(question_text))
            question_combos.append(combo)

            #append what was answered to the end of the list
            answer_entry = ttk.Entry(security_frame, width = 20)
            answer_entry.pack(side = "left", padx = 5, fill = "x", expand = True)
            answer_entries.append(answer_entry)

        #==================submit the newly created user (nested in open_register_window)
        def submit_registration():
            #retrieve what was entered in the boxes 
            first_name = register_entries["reg_first"].get().strip()
            last_name = register_entries["reg_last"].get().strip()
            email = register_entries["reg_email"].get().strip()
            password = register_entries["reg_pass"].get().strip()
            phone_number = register_entries["reg_phone"].get().strip()

            #confirm all fields have been accounted for
            if not all([first_name, last_name, email, password, phone_number]):
                messagebox.showerror("Error", "All personal information must be included", parent = reg_window)
                return

            security_answers_list = []
            selected_q_ids = set()

            #load selected questions in loop and their associated answers together through zip
            for combo, answer_entry in zip(question_combos, answer_entries):
                q_text = combo.get()
                answer = answer_entry.get().strip()

                #if not all questions answered, error
                if not answer:
                    messagebox.showerror("Error", "Please answer all 3 security questions", parent = reg_window)
                    return

                #check for duplicate security questions
                q_id = question_map.get(q_text)
                if q_id in selected_q_ids:
                    messagebox.showerror("Error", "Please answer all 3 security questions", parent = reg_window)
                    return

                #append answers to the list of answers
                selected_q_ids.add(q_id)
                security_answers_list.append((q_id, answer))

            #attempt to add the user through the mediator
            try:
                success = self.mediator.handle_user_creation(first_name, last_name, email, password, phone_number, security_answers_list)
                if success:
                    messagebox.showinfo("Success!", "Account created successfully! Please log in.", parent = reg_window)
                    reg_window.destroy()
                else:
                    messagebox.showerror("Error", "An account with this email may already exist.", parent = reg_window)

            #if user creation fails, error
            except Exception as e:
                messagebox.showerror("Error", "Failed to create user", parent = reg_window)

        #submit button for account registry
        ttk.Button(reg_window, text = "Register User Account", command = submit_registration).pack(side = "bottom", pady = 20)

     #==========================forgot password window
    def open_forgot_password_window(self):
        #setup for opening a new window
        forgot_window = tk.Toplevel(self.root)
        forgot_window.title("Reset Password")
        forgot_window.geometry("500x600")
        ttk.Label(forgot_window, text = "Reset Password", font = ("Arial", 14, "bold")).pack(pady = 15)

        #email input
        email_frame = ttk.Frame(forgot_window)
        email_frame.pack(fill = "x", padx = 30, pady = 10)
        ttk.Label(email_frame, text = "Enter Email:", width = 15).pack(side = "left")
        email_entry = ttk.Entry(email_frame, width = 30)
        email_entry.pack(side = "left", padx = 5, fill = "x", expand = True)

        #load button
        ttk.Button(forgot_window, text = "Load Security Questions", command = lambda: load_security_questions()).pack(pady = 5)
        
        #question container
        question_box = ttk.Frame(forgot_window)
        question_box.pack(fill = "both", expand = True, padx = 30, pady = 10)
        #initialize answer list
        answer_box = []

        new_pass_entry = None

        def load_security_questions():
            email = email_entry.get().strip()
            if not email:
                messagebox.showerror("Error", "Please enter your email.", parent = forgot_window)
                return

            #call helper function to display questions
            questions = self.mediator.handle_security_questions(email)

            if not questions:
                messagebox.showerror("Error", "Email not found.")
                return

            #clear previous entries if press reload button
            for entry in question_box.winfo_children():
                entry.destroy()
            answer_box.clear()

            #display the questions for the user and create entry boxes
            ttk.Label(question_box, text = "Answer the Security Questions:", font = ("Arial", 14, "bold")).pack(anchor = "w", pady = 5)
            for id, (q_id, q_text) in enumerate(questions):
                q_frame = ttk.Frame(question_box)
                q_frame.pack(fill = "x", pady = 5)
                ttk.Label(q_frame, text = f"Q{id+1}: {q_text}", wraplength = 420).pack(anchor = "w")
                #Entry Boxes
                answer_entry = ttk.Entry(q_frame, width = 40)
                answer_entry.pack(anchor = "w", pady = 2)
                answer_box.append((q_id, answer_entry))

            #new password section
            #since this function is nested, need a nonlocal variable to change the new password variable
            nonlocal new_pass_entry
            password_frame = ttk.Frame(question_box)
            password_frame.pack(fill = "x", pady = 10)
            
            ttk.Label(password_frame, text = "New Password:", width = 15).pack(side = "left")
            new_pass_entry = ttk.Entry(password_frame, width = 30, show = "*")
            new_pass_entry.pack(side = "left", padx = 5, fill = "x", expand = True)

            #submit button
            ttk.Button(question_box, text = "Submit Password Reset", command = submit_password_reset).pack(pady = 15)

        #password reset nested
        def submit_password_reset():
            email = email_entry.get().strip()
            new_password = new_pass_entry.get().strip()

            if not new_password:
                messagebox.showerror("Error", "Please enter a new password.", parent = forgot_window)
                return

            #intialize user answers dictionary
            user_answers = {}
            for q_id, entry in answer_box:
                answer = entry.get().strip()
                if not answer:
                    messagebox.showerror("Error", "Please answer all 3 security questions", parent = forgot_window)
                    return
                user_answers[q_id] = answer

            #call mediator 
            success = self.mediator.handle_forgot_password(email, user_answers, new_password)

            if success:
                messagebox.showinfo("Success", "Password was reset.", parent = forgot_window)
                forgot_window.destroy()
            else:
                messagebox.showerror("Error", "Password could not be changed, check your security answers.", parent = forgot_window)

#------------------------------------------------------------------------TAB 2: MY CARS TAB-----------------------------------------------------------------------------------
    #=====================create cars tab
    def create_car_tab(self):
        self.car_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.car_frame, text="My Cars")
        self.selected_car_id = None

        # Page label
        ttk.Label(self.car_frame, text="Add New Car", font=("Arial", 14, "bold")).pack(anchor="w", padx=50, pady=20)

        # Set up needed fields
        fields = [
            ("Make:", "make_in"), 
            ("Model:", "model_in"), 
            ("Year:", "year_in"),
            ("Mileage:", "miles_in"), 
            ("Daily Rate ($):", "rate_in"), 
            ("Pickup Location:", "location_in")
        ]

        # Load boxes and labels for text entry boxes
        self.car_entries = {}
        for label, key in fields:
            f = ttk.Frame(self.car_frame)
            f.pack(fill="x", padx=50, pady=2)
            ttk.Label(f, text=label, width=15).pack(side="left")
            entry = ttk.Entry(f, width=30)
            entry.pack(padx=5, side="left", fill="x")
            self.car_entries[key] = entry

        #all change buttons buttons frame
        button_frame = ttk.Frame(self.car_frame)
        button_frame.pack(anchor = "w", padx = 50, pady = 10)

        ttk.Button(button_frame, text="Save New Car", command=self.click_create_car).pack(side = "left", padx=10, pady=20)
        ttk.Button(button_frame, text="Update", command=self.click_update_car).pack(side = "left", padx=10, pady=20)
        ttk.Button(button_frame, text="Delete", command=self.click_delete_car).pack(side = "left", padx=10, pady=20)


        # Info for current cars & availability check
        header_row = ttk.Frame (self.car_frame)
        header_row.pack(fill = "x", padx = 50, pady = (5,10))

        ttk.Label(header_row, text="Your Current Cars", font=("Arial", 14, "bold")).pack(side = "left")

        ttk.Label(header_row, text = "Check Date (YYYY-MM-DD):").pack(side = "left", padx = (20,5))
        self.check_date_entry = ttk.Entry(header_row, width = 12)
        self.check_date_entry.pack(side = "left", padx = 5)
        self.date_status_label = ttk.Label(header_row, text = "")
        self.date_status_label.pack(side = "left", padx = 10)

        ttk.Button(header_row, text = "Check Date", command = self.check_car_availability).pack(side = "left", padx = 5)

        

        table_frame = ttk.Frame(self.car_frame)
        table_frame.pack(fill="both", expand=True, padx=50, pady=(0, 20))

        # Set up columns for tree under add car
        columns = ("ID", "Make", "Model", "Year", "Mileage", "Rate/Day", "Location")
        self.my_cars_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=5)
        self.my_cars_tree.pack(side="left", fill="both", expand=True)

        for col in columns:
            self.my_cars_tree.heading(col, text=col)
            self.my_cars_tree.column(col, width=80)

        #load data into form when selected
        def on_car_select(event):
            #pull the currently selected value in the tree
            selected_item = self.my_cars_tree.focus()
            if not selected_item:
                return
            #retrieve values associated with that item
            values = self.my_cars_tree.item(selected_item, "values")
            if values:
                self.selected_car_id = values[0]
                #map tree columns to key fields for selected item
                keys = ["make_in", "model_in", "year_in", "miles_in", "rate_in", "location_in"]
                tree_indices = [1, 2, 3, 4, 5, 6]

                #get key, tree combinations
                for key, id in zip(keys, tree_indices):
                    this_value = values[id]
                    #problems with dollar sign, so remove it
                    if key == "rate_in" and str(this_value).startswith("$"):
                        this_value = this_value[1:]
                    self.car_entries[key].delete(0, "end")
                    self.car_entries[key].insert(0, this_value)

        #register the event being changed
        self.my_cars_tree.bind("<<TreeviewSelect>>", on_car_select)

        # Fetch and display user's cars helper function
        def refresh_my_cars_table():
            for item in self.my_cars_tree.get_children():
                self.my_cars_tree.delete(item)

            user_cars = self.mediator.handle_user_cars()
            if not user_cars:
                return
            for car in user_cars:
                self.my_cars_tree.insert("", "end", values=(
                    car[0], car[1], car[2], car[3], car[4], f"${car[5]:.2f}", car[6], car[7]
                ))

            #clear selected data
            self.date_status_label.config(text = "")
            self.selected_car_id = None

        # Bind to self and load cars into table on opening the tab
        self.refresh_my_cars_table = refresh_my_cars_table
        self.refresh_my_cars_table()
    
    #========================build car on click
    def click_create_car(self):
        #check if a user session is open, because cars must be associated with an owner
        if not self.mediator.session.user_id:
            messagebox.showwarning("Warning", "Please log in first! Cars must have an Owner to be rent out.")
            return

        try:
            #set up each piece for the builder
            builder = RentalBuilder()
            builder.set_Make(self.car_entries["make_in"].get())
            builder.set_Model(self.car_entries["model_in"].get())
            builder.set_Year(int(self.car_entries["year_in"].get()))
            builder.set_Mileage(int(self.car_entries["miles_in"].get()))
            builder.set_Daily_Rate(float(self.car_entries["rate_in"].get()))
            builder.set_Location(self.car_entries["location_in"].get())

            #send built car to builder method through mediator
            owner_id = self.mediator.session.user_id
            success = self.mediator.handle_car_creation(builder, owner_id)

            if success:
                messagebox.showinfo("Success", "Car Listing successfully created!")
                self.refresh_my_cars_table()
            else:
                messagebox.showerror("Error", "Car Listing could not be created")

        except ValueError as e:
            messagebox.showerror("Validation Error", f"Invalid input type: {e}")

    def click_update_car(self):
        if not self.selected_car_id:
            print("No car selected to update")
            return

        #set all values including updated ones
        try:
            make = self.car_entries["make_in"].get()
            model = self.car_entries["model_in"].get()
            year = int(self.car_entries["year_in"].get())
            mileage = int(self.car_entries["miles_in"].get())
            rate = float(self.car_entries["rate_in"].get())
            location = self.car_entries["location_in"].get()

            success = self.mediator.handle_update_car(self.selected_car_id, make, model, year, mileage, rate, location)

            #refresh table after car is updated and delete the entries
            if success:
                self.refresh_my_cars_table()
                self.selected_car_id = None
                for entry in self.car_entries.values():
                    entry.delete(0, "end")
                print("Car updated")

        except ValueError:
            print("Error: please check fields")

    #delete car
    def click_delete_car(self):
        if not self.selected_car_id:
            print("No car selected to delete")
            return
        success = self.mediator.handle_car_deletion(self.selected_car_id)
        if success:
            self.refresh_my_cars_table()
            self.selected_car_id = None
            for entry in self.car_entries.values():
                entry.delete(0, "end")
            print("Car deleted!")

        #show availability for entered date
    def check_car_availability(self):
        if not self.selected_car_id:
            self.date_status_label.config(text = "Not Available")
            return
        entered_date = self.check_date_entry.get().strip()
        try:
            datetime.strptime(entered_date, "%Y-%m-%d")
        except ValueError:
            self.date_status_label.config(text = "Not Available")
            return
    
        is_available = self.mediator.handle_check_car_availability(int(self.selected_car_id), entered_date)
        self.date_status_label.config(text = "Available" if is_available else "Not Available")

    #--------------------------------------------------------------------TAB 3: SEARCH & BOOK TAB------------------------------------------------------------------------------
    #==============create search tab
    def create_search_tab(self):
        search_frame = ttk.Frame(self.notebook)
        self.notebook.add(search_frame, text = "Find & Book Cars")
        ttk.Label(search_frame, text = "Search Available Rentals", font = ("Arial", 14, "bold")).pack(anchor = "w", padx = 30, pady = 15)

        #search parameters
        input_frame = ttk.Frame(search_frame)
        input_frame.pack(fill = "x", padx = 30, pady = 5)

        #location parameter (inside a grid for easier formatting)
        ttk.Label(input_frame, text = "Location:").grid(row = 0, column = 0, sticky = "w", pady = 5)
        location_entry = ttk.Entry(input_frame, width = 25)
        location_entry.grid(row = 0, column = 1, padx = 5, pady = 5)

        #start date parameters
        ttk.Label(input_frame, text = "Start Date (YYY-MM-DD):").grid(row = 1, column = 0, sticky = "w", pady = 5)
        start_date_entry = ttk.Entry(input_frame, width = 25)
        start_date_entry.grid(row = 1, column = 1, padx = 5, pady = 5)

        #end date parameters
        ttk.Label(input_frame, text = "End Date (YYY-MM-DD):").grid(row = 2, column = 0, sticky = "w", pady = 5)
        end_date_entry = ttk.Entry(input_frame, width = 25)
        end_date_entry.grid(row = 2, column = 1, padx = 5, pady = 5)

        #max price parameters
        ttk.Label(input_frame, text = "Max Daily Rate($):").grid(row = 3, column = 0, sticky = "w", pady = 5)
        max_price_entry = ttk.Entry(input_frame, width = 25)
        max_price_entry.grid(row = 3, column = 1, padx = 5, pady = 5)

        #results section
        results_frame = ttk.Frame(search_frame)
        results_frame.pack(fill = "both", expand = True, padx = 30, pady = 10)

        #hierarchy view of results
        columns = ("ID", "Make", "Model", "Year", "Mileage", "Rate/Day", "Location")
        tree = ttk.Treeview(results_frame, columns = columns, show = "headings", height = 8)

        for col in columns:
            tree.heading(col, text = col)
            tree.column(col, width = 90)
        tree.pack(side = "left", fill = "both", expand = True)

        #nested function for searching
        def search_cars():
            #clear results
            for item in tree.get_children():
                tree.delete(item)

            #load search parameters
            location = location_entry.get().strip()
            start_date = start_date_entry.get().strip()
            end_date = end_date_entry.get().strip()
            max_price_string = max_price_entry.get().strip()

            if not location or not start_date or not end_date:
                messagebox.showerror("Error", "Please fill in a search field.")
                return

            #handle the string passed by get
            try:
                max_price = float(max_price_string) if max_price_string else None
            except ValueError:
                messagebox.showerror("Error", "Max daily rate must be valid.")
                return
            
            #mediator search
            available_cars = self.mediator.handle_car_search(location, start_date, end_date, max_price)

            if not available_cars:
                messagebox.showerror("Error", "No cars match your search!")
                return

            for car in available_cars:
                #insert the located table entries to the tree
                tree.insert("", "end", values = (car[0], car[2], car[3], car[4], car[5], f"${car[6]:.2f}", car[7]))

        #nested to book selected vehicle from search
        def book_selected_car():
            selected_car = tree.selection()
            if not selected_car:
                messagebox.showwarning("Warning", "Please select a car from your search result!")
                return

            #load car info needed for mediator
            car_info = tree.item(selected_car)['values']
            car_id = car_info[0]
            start_date = start_date_entry.get().strip()
            end_date = end_date_entry.get().strip()

            #mediator handle request and refresh search results (if successful)
            result = self.mediator.handle_car_booking(car_id, start_date, end_date)
            if not result:
                messagebox.showinfo("Error", f"Car is not available for the selected dates.")
                return

            #separate the returned values from the result
            booking_id, total_price, renter_id = result

            #auto_populate the payment tab
            self.booking_entry.delete(0, "end")
            self.booking_entry.insert(0, str(booking_id))

            owner_id = self.mediator.get_onwer_id(car_id)
            if owner_id is not None:
                self.owner_entry.delete(0, "end")
                self.owner_entry.insert(0, str(owner_id))

            self.amount_entry.delete(0, "end")
            self.amount_entry.insert(0, f"{total_price:.2f}")

            #switch to checkout tab
            self.notebook.select(self.pay_frame)

        def add_to_watchlist():
            selected_car = tree.selection()
            if not selected_car:
                messagebox.showwarning("Warning", "Please select a car for your watchlist")
                return

            #pull the car id
            car_info = tree.item(selected_car)['values']
            car_id = car_info[0]

            success = self.mediator.handle_add_to_watchlist(car_id)

            if success:
                messagebox.showinfo("Success", f"Car #{car_id} added to your watchlist!")
            else:
                messagebox.showerror("Error", "Could not add car to watchlist.")
        #define buttons now that functions have been created
        button_frame = ttk.Frame(search_frame)
        button_frame.pack(fill = "x", padx = 30, pady = 10)

        ttk.Button(button_frame, text = "Search Cars", command = search_cars).pack(side = "left", padx = (0,10))
        ttk.Button(button_frame, text = "Book This Car", command = book_selected_car).pack(side = "left")
        ttk.Button(button_frame, text = "Watch Car", command = add_to_watchlist).pack(side = "left")

    #--------------------------------------------------------------------TAB 4: PAYMENT TAB-----------------------------------------------------------------------------------
    #create payment tab
    def create_payment_tab(self):
        self.pay_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.pay_frame, text = "Checkout")

        ttk.Label(self.pay_frame, text = "Simulate Booking", font = ("Arial", 14, "bold")).pack(anchor = "w", pady=20)

        #booking entry box ---------------------------------------Change to auto add booking id if you can
        field1 = ttk.Frame(self.pay_frame)
        field1.pack(fill="x", padx = 50, pady = 5)
        ttk.Label(field1, text = "Booking ID", width = 15).pack(side = "left")
        self.booking_entry = ttk.Entry(field1, width = 30)
        self.booking_entry.pack(side = "left", fill = "x")

        #owner entry box -------------------------------------------change to auto add uid if you can
        field2 = ttk.Frame(self.pay_frame)
        field2.pack(fill="x", padx = 50, pady = 5)
        ttk.Label(field2, text="Owner User ID:", width=15).pack(side="left")
        self.owner_entry = ttk.Entry(field2, width = 30)
        self.owner_entry.pack(side = "left", fill = "x")

        #amount box
        field3 = ttk.Frame(self.pay_frame)
        field3.pack(fill="x", padx = 50, pady = 5)
        ttk.Label(field3, text="Amount($):", width=15).pack(side="left")
        self.amount_entry = ttk.Entry(field3, width = 30)
        self.amount_entry.pack(side = "left", fill = "x")

        #button to process payment
        ttk.Button(self.pay_frame, text = "Process Payment", command = self.click_on_payment).pack(pady = 25)

    #function for process payment button
    def click_on_payment(self):
        try:
            booking_id = int(self.booking_entry.get())
            owner_id = int(self.owner_entry.get())
            amount = float(self.amount_entry.get())

            #mediator checkout for proxy
            success = self.mediator.handle_booking_checkout(booking_id, owner_id, amount)

            if success:
                messagebox.showinfo("Success", "Payment verified and processed successfully")
            else:
                messagebox.showerror("Payment Failed", "Please reenter the numbers and try again")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers")

    #--------------------------------------------------------------------TAB 5: NOTIFICATION TAB-----------------------------------------------------------------------------------
    #create tab for the notifications
    def create_notifications_tab(self):
        notification_frame = ttk.Frame(self.notebook)
        self.notebook.add(notification_frame, text = "Notifications")

        ttk.Label(notification_frame, text = "Your Notifications", font = ("Arial", 14, "bold")).pack(pady=15)

        #table for results of notification query
        notification_results = ttk.Frame(notification_frame)
        notification_results.pack(fill = "both", expand = True, padx = 50, pady = 10)

        columns = ("ID", "Type", "Title", "Message")
        self.notification_tree = ttk.Treeview(notification_results, columns = columns, show = "headings", height = 10)

        #load column headers
        self.notification_tree.heading("ID", text = "ID")
        self.notification_tree.column("ID", width = 50, stretch = False)

        self.notification_tree.heading("Type", text = "Type")
        self.notification_tree.column("Type", width = 120)

        self.notification_tree.heading("Title", text = "Title")
        self.notification_tree.column("Title", width = 180)

        self.notification_tree.heading("Message", text = "Message")
        self.notification_tree.column("Message", width = 400)

        self.notification_tree.pack(side = "left", fill = "both", expand = True)

        #scrollbar for notifications
        scrollbar = ttk.Scrollbar(notification_results, orient = "vertical", command = self.notification_tree.yview)
        scrollbar.pack(side = "right", fill = "y")
        self.notification_tree.configure(yscrollcommand= scrollbar.set)

        #nested function to refresh notifications
        def refresh_notifications():
            #clear list
            for item in self.notification_tree.get_children():
                self.notification_tree.delete(item)

            #fetch notifications from mediator
            notifications = self.mediator.handle_get_notifications()

            if not notifications:
                self.notification_tree.insert("", "end", values = ("", "", "No new notifications", ""))
                return 
            for entry in notifications:
                self.notification_tree.insert("", "end", values = entry)

        self.refresh_notifications_table = refresh_notifications
        
        #initialize buttons
        notification_buttons = ttk.Frame(notification_frame)
        notification_buttons.pack(fill = "x", padx = 30, pady = 15)

        ttk.Button(notification_buttons, text = "Refresh Notifications", command = refresh_notifications).pack(side = "left")
        refresh_notifications()

    #--------------------------------------------------------------------TAB 6: MESSAGE TAB-----------------------------------------------------------------------------------
    #create messages tab
    def create_messages_tab(self):
        self.messages_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.messages_frame, text = "Messages")

        ttk.Label(self.messages_frame, text = "Messages", font = ("Arial", 14, "bold")).pack(anchor = "w", pady=20)

        #recipient select box
        recipient_frame = ttk.Frame(self.messages_frame)
        recipient_frame.pack(fill = "x", padx = 20, pady = 5)
        ttk.Label(recipient_frame, text = "Recipient:", width = 15).pack(side = "left")
        self.recipient_entry = ttk.Entry(recipient_frame, width=15)
        self.recipient_entry.pack(side = "left", padx = 5)
        ttk.Button(recipient_frame, text = "Load Chats", command = self.load_chat_history).pack(side = "left", padx = 5)

        #chat history box
        self.chat_display = tk.Text(self.messages_frame, height = 20, width = 80, state = "disabled")
        self.chat_display.pack(padx = 20, pady = 10, fill = "both", expand = True)

        #message box & send button
        input_frame = ttk.Frame(self.messages_frame)
        input_frame.pack(fill = "x", padx = 20, pady = 10)

        self.messages_entry = ttk.Entry(input_frame, width = 60)
        self.messages_entry.pack(side = "left", padx = 5, fill = "x", expand = True)

        #allow use of Enter button to send messages
        self.messages_entry.bind("<Return>", lambda event = None: self.send_chat_message())

        ttk.Button(input_frame, text = "Send Message", command = self.send_chat_message).pack(side = "left", padx = 5)

        #load signed in user's chat history
    def load_chat_history(self):
        if not self.mediator.session.user_id:
            messagebox.showwarning("Error","Please log in to view messages")
            return

        try:
            other_user_id = int(self.recipient_entry.get())
            messages_list = self.mediator.handle_get_conversation(other_user_id)

            self.chat_display.config(state = "normal")
            self.chat_display.delete("1.0", tk.END)

            if not messages_list:
                self.chat_display.insert(tk.END, "No messages with this user!")
            else:
                current_user = self.mediator.session.user_id
                for message_id, sender_id, reciever_id, content, timestamp, is_read in messages_list:
                    #label the sender correctly depending on who is logged in
                    if sender_id == current_user:
                        sender_label = "You" 
                    else: 
                        sender_label = f"User {sender_id}"
                    self.chat_display.insert(tk.END, f"[{timestamp}]{sender_label}:\n{content}\n\n")
                
            self.chat_display.config(state = "disabled")
            
            #scroll to the bottom of the chat history
            self.chat_display.see(tk.END)

        except ValueError:
            messagebox.showerror("Error", "Enter a valid recipient")

    #send message
    def send_chat_message(self):
        if not self.mediator.session.user_id:
            messagebox.showwarning("Error","Please log in to view messages")
            return

        try:
            other_user_id = int(self.recipient_entry.get())
            content = self.messages_entry.get()

            #if a message is empty, don't send
            if not content:
                return

            #attempt send
            success = self.mediator.handle_send_message(other_user_id, content)
            if success:
                self.messages_entry.delete(0, tk.END)
                self.load_chat_history() 
            else:
                messagebox.showerror("Error", "Message could not be sent, please retry")

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid recipient")
                                              
#--------------------------------------------------------------------------------MAIN-----------------------------------------------------------------------------------
if __name__ == "__main__":
    database.setup_database()
    root = tk.Tk()
    root.state('zoomed')
    app = DriveShareGUI(root)
    root.mainloop()



