# Connect to on prem Sql Server using pyodbc
import pyodbc
import tkinter as tk  # for password prompt dialog
from tkinter import simpledialog

# Create a hidden root window for the dialog
root = tk.Tk()
root.withdraw()  # Hide the main window

# Prompt for password
password = simpledialog.askstring("Password", "Enter your login password:", show='*')

# Prompt for snake name
snake_name = simpledialog.askstring("Snake Name", "Enter the snake name:")

# Prompt for venomous flag (0 or 1)
venomous_input = simpledialog.askstring(
    "Venomous Flag",
    "Is the snake venomous?\nEnter 1 for Yes, 0 for No:"
)

# Validate venomous flag
while venomous_input not in ("0", "1"):
    venomous_input = simpledialog.askstring(
        "Venomous Flag - Invalid Input",
        "Invalid value.\nEnter 1 for Yes, 0 for No:"
    )

venomous_flag = int(venomous_input)

# Close Tk window
root.destroy()

# Connection details
server_name = 'localhost'
database_name = 'PythonPractice'
username = 'AllisonLovesPythons'

# Construct connection string
connection_string = (
    f'Driver={{ODBC Driver 17 for SQL Server}};'
    f'Server={server_name};'
    f'Database={database_name};'
    f'UID={username};'
    f'PWD={password};'
)

try:
    # Connect
    cnxn = pyodbc.connect(connection_string)
    cursor = cnxn.cursor()
    print("Login connection successful! Woo hoo!!!")

    # INSERT new snake using parameters to avoid SQL injection!!!!!!!!!!
    insert_query = """
        INSERT INTO Snake (snakeName, venomous)
        VALUES (?, ?)
    """

    cursor.execute(insert_query, (snake_name, venomous_flag))
    cnxn.commit()
    print("\nInserted new snake successfully!\n")

    # SELECT all snakes--no user input here, so direct query is not risky
    cursor.execute("SELECT snakeName, venomous FROM Snake")

    for row in cursor:
        print(row)

except pyodbc.Error as ex:
    print(f"Error connecting to SQL Server: {ex.args[0]}")

finally:
    # Clear password from memory
    del password

    # Close connection objects
    if 'cursor' in locals() and cursor:
        cursor.close()
    if 'cnxn' in locals() and cnxn:
        cnxn.close()
