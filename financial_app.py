
import csv
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkcalendar import DateEntry

class ExpenseTrackerApp: #main application class
    def __init__(self, root): #runs automatically when class is called
        self.root = root #sets root variable to the tkinter root window
        self.root.title("Personal Expense Tracker") #sets title of the window
        self.root.geometry("900x650") #sets size of the window
        self.root.config(bg="#121212") #sets background color of the window
        self.root.config(bg="#DB9F3F") #sets background color of the window

        # Configure root grid
        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.expenses = []
        self.income = []

        # Title
        title = tk.Label(root, text="Personal Expense Tracker",font=("Arial", 20, "bold"), fg="#00ff99", bg="#121212")
        title.grid(row=0, column=0, sticky="ew", padx=10, pady=10)

        # Form frame
        form_frame = tk.Frame(root, bg="#121212")
        form_frame.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        form_frame.grid_columnconfigure(1, weight=0)

        tk.Label(form_frame, text="Date:", fg="white", bg="#121212",
                 font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        tk.Label(form_frame, text="Type:", fg="white", bg="#121212",
                 font=("Arial", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        tk.Label(form_frame, text="Category:", fg="white", bg="#121212",
                 font=("Arial", 12)).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        tk.Label(form_frame, text="Amount ($):", fg="white", bg="#121212",
                 font=("Arial", 12)).grid(row=3, column=0, padx=5, pady=5, sticky="w")

        self.date_var = tk.StringVar() #variable to hold date value
        self.operation_var = tk.StringVar() #variable to hold operation type (income/expense)
        self.category_var = tk.StringVar() #variable to hold category value
        self.amount_var = tk.StringVar() #variable to hold amount value

        # Calendar widget for date
        self.date_entry = DateEntry(form_frame, textvariable=self.date_var, date_pattern="yyyy-mm-dd", font=("Arial", 12), width=15)
        self.date_entry.grid(row=0, column=1, sticky="w", pady=5)
    
        ops = ["Income", "Expense"]
        self.operation = ttk.Combobox(form_frame, textvariable=self.operation_var, values=ops, state="readonly", font=("Arial", 12), width=15)
        self.operation.grid(row=1, column=1, sticky="w", pady=5)
        self.operation.current(0)

        def update_categories(event=None): #updates category options based on operation type
            value = self.operation_var.get() #gets current operation type
            if value == "Income":
                categories = ["Salary", "Interest", "Gift", "Other Income"]
            else:
                categories = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Other"]
            self.category_combo["values"] = categories
            self.category_combo.current(0)
            self.category_var.set(categories[0])

        self.category_combo = ttk.Combobox(form_frame, textvariable=self.category_var, state="readonly", font=("Arial", 12), width=15) #category dropdown
        self.category_combo.grid(row=2, column=1, sticky="w", pady=5)

        self.operation.bind("<<ComboboxSelected>>", update_categories) #when you change operation type, it forces you to change category too
        update_categories()

        self.amount_entry = tk.Entry(form_frame, textvariable=self.amount_var, font=("Arial", 12), width=15) #enter amount
        self.amount_entry.grid(row=3, column=1, sticky="w", pady=5)

        add_btn = tk.Button(form_frame, text="Add", font=("Arial", 14, "bold"), bg="#00ff99", fg="#000", command=self.add_expense) #button to add expense
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # Filter frame for month/year
        filter_frame = tk.Frame(root, bg="#DB9F3F")
        filter_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)

        tk.Label(filter_frame, text="Year:", font=("Arial", 12), bg="#DB9F3F").pack(side=tk.LEFT, padx=5) #label for year
        self.year_var = tk.StringVar(value=str(datetime.now().year))
        year_combo = ttk.Combobox(filter_frame, textvariable=self.year_var,values=[str(y) for y in range(datetime.now().year - 10, datetime.now().year +1)], width=6) #dropdown for year
        year_combo.pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="Month:", font=("Arial", 12), bg="#DB9F3F").pack(side=tk.LEFT, padx=5) #label for month
        self.month_var = tk.StringVar(value=str(datetime.now().month)) #variable to hold month value
        month_combo = ttk.Combobox(filter_frame, textvariable=self.month_var, values=[str(m) for m in range(1, 13)], width=4) #dropdown for month
        month_combo.pack(side=tk.LEFT, padx=5)

        summary_btn = tk.Button(filter_frame, text="Show Summary", font=("Arial", 12), bg="#00ff99", command=self.show_summary) #button to show summary
        summary_btn.pack(side=tk.LEFT, padx=10)

        compare_btn = tk.Button(filter_frame, text="Compare Income vs Expenses", font=("Arial", 12), bg="#00ff99", command=self.show_comparison) #button to compare income vs expenses
        compare_btn.pack(side=tk.LEFT, padx=10)

        # List frame
        list_frame = tk.Frame(root)
        list_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=10)
        self.root.grid_rowconfigure(3, weight=1)

        self.expense_listbox = tk.Listbox(list_frame, font=("Arial", 12)) #listbox to show expenses/income
        self.expense_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True) 

        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL) #scrollbar for listbox
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.expense_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.expense_listbox.yview)

        self.load_previous_data() #loads previous data from csv file
        self.expense_listbox.bind("<BackSpace>", self.delete_selected)  #binds backspace key to delete selected item

    def csv_op(self, data=None, operator="read"): #function to read/write csv file
        filename = "financial_data.csv"
        open(filename, mode="a").close()
        if operator == "read":
            with open(filename, mode="r") as file:
                return [row for row in csv.reader(file) if row]
        elif operator == "write" and data:
            with open(filename, mode="a", newline="") as file:
                csv.writer(file).writerow(data)

    def load_previous_data(self): #loads previous data from csv file
        for row in self.csv_op(operator="read"):
            try:
                date_str, op, category, amount_str = row #unpacks row data
                date_obj = datetime.strptime(date_str, "%Y-%m-%d") #converts string to datetime object
                amount = float(amount_str)  #converts amount to float
                display = f"{date_obj.date()} | [{op}] {category} | {'+' if op=='Income' else '-'}${amount:.2f}" #formats display string
                if op == "Income": 
                    self.income.append((date_obj, category, amount))
                else:
                    self.expenses.append((date_obj, category, amount))
                self.expense_listbox.insert(tk.END, display)
            except ValueError:
                continue

    def add_expense(self): #function to add expense/income
        date_str = self.date_var.get().strip()
        op = self.operation_var.get().strip() 
        category = self.category_var.get().strip()
        amount_str = self.amount_var.get().strip()
        try: #for not crashing on invalid input
            date_obj = datetime.strptime(date_str, "%Y-%m-%d") #converts string to datetime object
            amount = float(amount_str) #converts amount to float
            if amount <= 0: 
                raise ValueError("Amount must be positive")
        except Exception as e: #handles invalid input
            messagebox.showerror("Invalid Input", f"Error: {e}")
            return
        display = f"{date_obj.date()} | [{op}] {category} | {'+' if op=='Income' else '-'}${amount:.2f}" #formats display string
        if op == "Income": 
            self.income.append((date_obj, category, amount)) 
        else:
            self.expenses.append((date_obj, category, amount)) #adds to expenses list
        self.expense_listbox.insert(tk.END, display) #inserts into listbox
        self.expense_listbox.see(tk.END) #scrolls to the end of the listbox
        self.csv_op([date_str, op, category, amount_str], "write") #writes to csv file
        self.amount_var.set("") #clears amount entry

    def delete_selected(self, event=None): #function to delete selected expense/income
        selection = self.expense_listbox.curselection() #gets selected item
        if not selection: #Error handling for no selection
            return
        index = selection[0]
        display_text = self.expense_listbox.get(index)
        if not messagebox.askyesno("Delete", f"Delete this transaction?\n{display_text}"): #confirmation dialog
            return
        self.expense_listbox.delete(index) #deletes from listbox
        self.remove_from_csv(display_text) #removes from csv file

    def remove_from_csv(self, display_text): #function to remove entry from csv file
        filename = "financial_data.csv" #csv file name
        rows = self.csv_op(operator="read") #reads all rows from csv
        new_rows = [] #list to hold rows to keep
        for row in rows: #iterates through rows
            date_str, op, category, amount_str = row
            formatted = f"{date_str} | [{op}] {category} | {'+' if op=='Income' else '-'}${float(amount_str):.2f}" #formats row for comparison
            if formatted != display_text: #if not matching, keep the row
                new_rows.append(row) #adds row to new_rows
        with open(filename, mode="w", newline="") as file: #writes back to csv file
            csv.writer(file).writerows(new_rows) #writes all rows except the deleted one

    def show_summary(self): #function to show expense summary
        year = self.year_var.get() #gets selected year
        month = self.month_var.get() #gets selected month
        summary = {} #dictionary to hold summary data
        for date_obj, category, amount in self.expenses: #iterates through expenses
            if date_obj.strftime("%Y") == year and date_obj.strftime("%m") == month.zfill(2):#checks if date matches selected month/year
                summary[category] = summary.get(category, 0) + amount #sums amounts by category
        if not summary: #if no data for selected month/year
            messagebox.showinfo("No Data", f"No expenses for {year}-{month}.")
            return
        categories = list(summary.keys())
        amounts = list(summary.values())
        chart_win = tk.Toplevel(self.root)
        chart_win.title(f"Expense Summary for {year}-{month}")
        chart_win.geometry("600x400")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.pie(amounts, labels=categories, autopct="%1.1f%%", startangle=90)
        ax.set_title(f"Expenses for {year}-{month}", fontsize=14, fontweight="bold")
        canvas = FigureCanvasTkAgg(fig, master=chart_win) #embeds matplotlib chart in tkinter
        canvas.draw() #draws the chart
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True) #packs the chart widget

    def show_comparison(self): #function to show income vs expenses comparison
        year = self.year_var.get() #gets selected year
        month = self.month_var.get() #gets selected month
        total_income = sum(amount for date_obj, _, amount in self.income if date_obj.strftime("%Y") == year and date_obj.strftime("%m") == month.zfill(2)) #sums income for selected month/year
        total_expense = sum(amount for date_obj, _, amount in self.expenses if date_obj.strftime("%Y") == year and date_obj.strftime("%m") == month.zfill(2)) #sums expenses for selected month/year
        if total_income == 0 and total_expense == 0: #if no data
            messagebox.showinfo("No Data", f"No income or expenses for {year}-{month}.")
            return
        chart_win = tk.Toplevel(self.root) #creates new window
        chart_win.title(f"Income vs Expenses for {year}-{month}") #sets title
        chart_win.geometry("600x400") #sets size
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(["Income", "Expenses"], [total_income, total_expense], color=["green", "red"])
        ax.set_ylabel("Amount ($)")
        ax.set_title(f"Income vs Expenses for {year}-{month}", fontsize=14, fontweight="bold")
        canvas = FigureCanvasTkAgg(fig, master=chart_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

if __name__ == "__main__": #runs the app
    root = tk.Tk() #creates root window
    app = ExpenseTrackerApp(root) # creates app instance
    root.mainloop() #starts the tkinter main loop