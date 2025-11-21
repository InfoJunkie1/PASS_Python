#Connect to on prem Sql Server using pyodbc
import pyodbc
import getpass
import tkinter as tk #for password prompt dialog
from tkinter import simpledialog

# Create a hidden root window for the dialog
root = tk.Tk()
root.withdraw() # Hide the main window

# Prompt for password
password = simpledialog.askstring("Password", "Enter your login password:", show='*')

# Connection string details
# Replace with your actual server name, database name, username, and password (use 
server_name = 'localhost'  # e.g., 'DESKTOP-TLF7IMQ\\SQLEXPRESS' or 'localhost'
database_name = 'PythonPractice'
username = 'AllisonLovesPythons'
# password = getpass.getpass("Enter your login password: ") this is replaced by the dialog prompt above

#close the tkinter root window to prevent it from hanging
root.destroy()

# Construct the connection string
# Use 'Driver={ODBC Driver 17 for SQL Server}' or similar based on your installed driver
connection_string = (
    f'Driver={{ODBC Driver 17 for SQL Server}};'
    f'Server={server_name};'
    f'Database={database_name};'
    f'UID={username};'
    f'PWD={password};'
)

try:
    # Establish the connection
    cnxn = pyodbc.connect(connection_string)
    cursor = cnxn.cursor()
    print("Connection successful! Woo hoo!!!")

    # Execute a sample query
    cursor.execute("SELECT snakeName, venomous FROM Snake")  # Replace with your table name and columns

    # Fetch and print results
    for row in cursor:
        print(row)

except pyodbc.Error as ex:
    sqlstate = ex.args[0]
    print(f"Error connecting to SQL Server: {sqlstate}")

finally:
    # Clear password from memory for security
    del password

   #Close the cursor and connection
    if 'cursor' in locals() and cursor:
        cursor.close()
    if 'cnxn' in locals() and cnxn:
        cnxn.close()
