

#login, signin, deposit, withdraw,transfer funds, loan, transaction history, logout


import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import mysql.connector


class LoanType:
    def __init__(self,name,interest_rate,max_amount):
        self.name=name
        self.interest_rate=interest_rate
        self.max_amount=max_amount

class BankingApp:
    def __init__(self,root):
        self.root=root
        self.root.title("Honey's Banking System")
        self.root.geometry("1920x1200")
        self.root.config(bg="#5B7C99")
        self.current_user=None
        self.init_ui()

    def init_ui(self):
        tk.Label(self.root, text="💰 Welcome to The RCB Bank", font=("Arial", 28, "bold"), bg="#5B7C99", fg="gold").pack(pady=10)
        tk.Label(self.root, text=" Please Login If you have an existing RCB bank account,if not then please Make your new  RCB bank account by Signing up", font=("Arial", 16, "bold"), bg="#5B7C99", fg="gold").pack(pady=10)
        tk.Button(self.root, text="🔑 Login", font=("Arial", 20, "bold"), bg="gold", fg="black", command=self.login).pack(pady=5)
        tk.Button(self.root, text="📝 Sign Up", font=("Arial", 20, "bold"), bg="gold", fg="black", command=self.sign_up).pack(pady=5)

    def connect_db(self):
        return mysql.connector.connect(**DB_CONFIG)

    def login(self):
        email = simpledialog.askstring("Login", "Enter Email:")
        password = simpledialog.askstring("Login", "Enter Password:", show="*")

        conn = self.connect_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            self.current_user = user
            messagebox.showinfo("Success", "Login Successful!")
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Credentials!")

    def sign_up(self):
        name = simpledialog.askstring("Sign Up", "Enter Name:")
        email = simpledialog.askstring("Sign Up", "Enter Email:")
        password = simpledialog.askstring("Sign Up", "Create Password:", show="*")

        conn = self.connect_db()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (name, email, password, balance) VALUES (%s, %s, %s, %s)", (name, email, password, 0.0))
            conn.commit()
            messagebox.showinfo("Success", "Account Created! Please Login.")
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Email already exists!")
        finally:
            conn.close()

    def show_dashboard(self):
        self.clear_screen()
        self.refresh_balance()

        tk.Label(self.root, text=f"Welcome, {self.current_user['name']}", font=("Arial", 22, "bold"), bg="#5B7C99", fg="gold").pack(pady=10)
        tk.Label(self.root, text=f"💵 Balance: ${self.current_user['balance']:.2f}", font=("Arial", 20, "bold"), bg="#5B7C99", fg="white").pack(pady=5)

        btn_style = {"font": ("Arial", 16, "bold"), "fg": "black", "bg": "gold", "width": 20, "height": 3}

        tk.Button(self.root, text="💰 Deposit", **btn_style, command=self.deposit_money).pack(pady=5)
        tk.Button(self.root, text="🏧 Withdraw", **btn_style, command=self.withdraw_money).pack(pady=5)
        tk.Button(self.root, text="🔄 Transfer Funds", **btn_style, command=self.transfer_money).pack(pady=5)
        tk.Button(self.root, text="📄 Request Loan", **btn_style, command=self.request_loan).pack(pady=5)
        tk.Button(self.root, text="📜 Transaction History", **btn_style, command=self.view_transactions).pack(pady=5)
        tk.Button(self.root, text="🚪 Logout", font=("Arial", 12, "bold"), bg="red", fg="white", command=self.logout).pack(pady=10)

    def refresh_balance(self):
        conn = self.connect_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT balance FROM users WHERE id=%s", (self.current_user['id'],))
        updated_balance = cursor.fetchone()['balance']
        self.current_user['balance'] = updated_balance
        conn.close()

    def deposit_money(self):
        amount = simpledialog.askfloat("Deposit Money", "Enter Amount to Deposit:")
        if amount and amount > 0:
            self.update_balance(amount, "Deposit")
            messagebox.showinfo("Success", f"${amount:.2f} Deposited Successfully!")
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Deposit Amount!")

    def withdraw_money(self):
        amount = simpledialog.askfloat("Withdraw Money", "Enter Amount to Withdraw:")
        if amount and amount > 0:
            self.refresh_balance()
            if amount <= self.current_user['balance']:
                self.update_balance( -amount, "Withdrawal")
                messagebox.showinfo("Success", f"${amount:.2f} Withdrawn Successfully!")
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "Insufficient Balance!")
        else:
            messagebox.showerror("Error", "Invalid Withdrawal Amount!")

    def transfer_money(self):
        recipient_email = simpledialog.askstring("Transfer Funds", "Enter Recipient's Email:")
        amount = simpledialog.askfloat("Transfer Funds", "Enter Amount to Transfer:")

        if recipient_email and amount and amount > 0 and amount <= self.current_user['balance']:
            conn = self.connect_db()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id FROM users WHERE email=%s", (recipient_email,))
            recipient = cursor.fetchone()

            if recipient:
                cursor.execute("UPDATE users SET balance = balance - %s WHERE id=%s", (amount, self.current_user['id']))
                cursor.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, recipient['id']))
                cursor.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, %s, %s)",
                               (self.current_user['id'], f"Transfer to {recipient_email}", -amount))
                cursor.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, %s, %s)",
                               (recipient['id'], f"Transfer from {self.current_user['email']}", amount))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", f"${amount:.2f} Transferred to {recipient_email} Successfully!")
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "Recipient Email Not Found!")
        else:
            messagebox.showerror("Error", "Invalid Transfer Details!")

    def view_transactions(self):
        conn = self.connect_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT type, amount FROM transactions WHERE user_id=%s ORDER BY id DESC", (self.current_user['id'],))
        transactions = cursor.fetchall()
        conn.close()

        history = "\n".join([f"{t['type']}: ${t['amount']:.2f}" for t in transactions])
        messagebox.showinfo("Transaction History", history if history else "No transactions found.")

    def request_loan(self):

        loan_types = [
            LoanType("Personal Loan", 8.5, 50000),
            LoanType("Home Improvement Loan", 6.5, 100000),
            LoanType("Education Loan", 5.5, 75000),
            LoanType("Vehicle Loan", 7.0, 60000),
            LoanType("Business Loan", 9.5, 200000)
        ]


        loan_window = tk.Toplevel(self.root)
        loan_window.title("Loan Request")
        loan_window.geometry("1920x1200")
        loan_window.config(bg="#5B7C99")

        tk.Label(loan_window, text="Select Loan Type", font=("Arial", 14, "bold"), bg="#5B7C99", fg="gold").pack(pady=10)


        loan_var = tk.StringVar()
        loan_dropdown = ttk.Combobox(loan_window, textvariable=loan_var,
                                     values=[f"{loan.name} (Rate: {loan.interest_rate}%, Max: ${loan.max_amount})"
                                             for loan in loan_types],
                                     state="readonly", width=40)
        loan_dropdown.pack(pady=10)


        tk.Label(loan_window, text="Loan Amount", font=("Arial", 14, "bold"), bg="#5B7C99", fg="gold").pack(pady=5)
        amount_var = tk.DoubleVar()
        amount_entry = tk.Entry(loan_window, textvariable=amount_var, font=("Arial", 12), width=30)
        amount_entry.pack(pady=5)


        tk.Label(loan_window, text="Loan Purpose", font=("Arial", 14, "bold"), bg="#5B7C99", fg="gold").pack(pady=5)
        purpose_var = tk.StringVar()
        purpose_entry = tk.Entry(loan_window, textvariable=purpose_var, font=("Arial", 12), width=30)
        purpose_entry.pack(pady=5)

        def process_loan():

            if not loan_var.get():
                messagebox.showerror("Error", "Please select a loan type!")
                return


            selected_loan_index = loan_dropdown.current()
            selected_loan = loan_types[selected_loan_index]


            amount = amount_var.get()
            if not amount or amount <= 0:
                messagebox.showerror("Error", "Please enter a valid loan amount!")
                return


            if amount > selected_loan.max_amount:
                messagebox.showerror("Error", f"Loan amount exceeds maximum of ${selected_loan.max_amount}")
                return


            purpose = purpose_var.get().strip()
            if not purpose:
                messagebox.showerror("Error", "Please enter loan purpose!")
                return


            interest_rate = selected_loan.interest_rate
            monthly_interest = interest_rate / 12 / 100
            loan_term_months = 60
            monthly_payment = amount * (monthly_interest * (1 + monthly_interest)**loan_term_months) / ((1 + monthly_interest)**loan_term_months - 1)
            total_interest = (monthly_payment * loan_term_months) - amount


            confirm_message = (
                f"Loan Details:\n"
                f"Type: {selected_loan.name}\n"
                f"Amount: ${amount:.2f}\n"
                f"Interest Rate: {interest_rate}%\n"
                f"Purpose: {purpose}\n"
                f"Monthly Payment: ${monthly_payment:.2f}\n"
                f"Total Interest: ${total_interest:.2f}\n\n"
                "Do you confirm this loan?"
            )

            if messagebox.askyesno("Confirm Loan", confirm_message):

                conn = self.connect_db()
                cursor = conn.cursor()

                try:

                    cursor.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, self.current_user['id']))
                    cursor.execute(
                        "INSERT INTO transactions (user_id, type, amount) VALUES (%s, %s, %s)",
                        (self.current_user['id'], f"Loan: {selected_loan.name}", amount)
                    )

                    cursor.execute(
                        "INSERT INTO loans (user_id, loan_type, amount, interest_rate, purpose, monthly_payment, total_interest) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                        (self.current_user['id'], selected_loan.name, amount, interest_rate, purpose, monthly_payment, total_interest)
                    )

                    conn.commit()
                    messagebox.showinfo("Loan Approved", f"Loan of ${amount:.2f} has been approved and transferred to your account!")
                    loan_window.destroy()
                    self.show_dashboard()
                except Exception as e:
                    messagebox.showerror("Error", f"Loan processing failed: {str(e)}")
                finally:
                    conn.close()


        confirm_btn = tk.Button(loan_window, text="Process Loan", command=process_loan,
                                font=("Arial", 12, "bold"), bg="gold", fg="black")
        confirm_btn.pack(pady=10)

    def update_balance(self, amount, transaction_type):
        conn = self.connect_db()
        cursor = conn.cursor()


        cursor.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, self.current_user['id']))


        cursor.execute("INSERT INTO transactions (user_id, type, amount) VALUES (%s, %s, %s)",
                        (self.current_user['id'], transaction_type, amount))

        conn.commit()
        conn.close()

        self.refresh_balance()

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def logout(self):
        self.current_user = None
        self.clear_screen()
        self.init_ui()


DB_CONFIG = {
    "host":"localhost",
    "user":"root",
    "password":"honey",
    "database":"banks"
}

if __name__ == "__main__":
    root = tk.Tk()
    app = BankingApp(root)
    root.mainloop()