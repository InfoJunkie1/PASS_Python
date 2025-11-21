x = 42       # an integer
x = 'hello'  # now a string

# demo: variables and dynamic typing
x = 100
print("x is", x, "of type", type(x))

x = "DBA loves Python"
print("x is now", x, "of type", type(x))

import pandas as pd

# create a DataFrame from a dict of lists
data = {
    "database": ["prod", "test", "dev"],
    "connections": [120, 15, 7],
    "cpu_pct": [75.3, 20.5, 5.1]
}
df = pd.DataFrame(data)

print(df)
print("\nAverage CPU usage:", df["cpu_pct"].mean())

# demo: simple function
def greet_dba(name):
    return f"Hello, {name}! Ready to automate?"

print(greet_dba("Alice"))
print(greet_dba("Bob"))

