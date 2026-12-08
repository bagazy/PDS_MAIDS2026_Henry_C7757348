
#Good Indentation
x = 3
if x > 5:
    print("Valid")
else:
    print("Valid")

#Line Length Keep lines under 79 charactersUse line breaks for long conditions
#Good

#if (value > 10 and user_is_active and not debug_mode):Whitespace Rules Around operators Add spaces around operators

#After commas Always add space


numbers = [1, 2, 3, 4]
#Bad
numbers = [1,2,3,4]






#Blank Lines
#Use blank lines to separate functions
#Use 2 blank lines between top-level functions/classes
#Comments


#Write meaningful comments
#Start comments with # and one space
#Good


# Calculate total marks
x = 2
y = 4
total = sum(x,y)
print(total)
#Avoid obvious comments
# Add x and y


#Docstrings (Required for Functions)
# Use triple quotes
#Explain purpose, not every step
def calculate_average(numbers):"""
Returns the average of a list of numbers.
"""
#Boolean Comparisons Use Pythonic style
#Good
#if is_active:
#Bad
#if is_active == True:
#Imports Place imports at the top One import per line

#Avoid Multiple Statements per Line Bad
#Good
x = 2
if x > 5:
   print(x)
else:
    print("Not valid")
#String Formatting Prefer f-strings
#Good
name = "Alex"
print(f"Hello {name}")