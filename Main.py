import sqlite3
from datetime import datetime

active_filters = []

# Run this class to control what the program returns
"""
    The main method. Lists a variety of keywords to extract keyword.
    Keywords:   INSERT INCOME, name, category, amount
                INSERT SPENDING, name, category, amount   
                INSERT LIST      
                INSERT CATEGORY  
                LIST CATEGORYS
                LIST
                REMOVE INCOME, id/name
                REMOVE SPENDINGS, id/name
                BALANCE
                PRINT
                FILTER, month = march, value </=/> xx, category = food
                REMOVE ALL
                EXIT,
    
    Categorys: FOOD, ENTERTAINMENT, STUDY, etc
"""

def main():
    # Basic setup for the DB
    conn = sqlite3.connect("spendings.db")
    cursor = conn.cursor()
    create_tables(cursor)  # Make sure tables exist before we interact with them
    # Backbone, accepting input over the console
    while True:
        # 
        keyword = input("Enter keyword or enter \"KEYWORDS\" for a list of all existing keywords: ")  
        parts = keyword.split(",")
        keyword, *variables = parts
        keyword = keyword.upper()
        try:
            # INSERT INCOME: Adds a new income row to the earnings table
            if   keyword == "INSERT INCOME":  
                variables.append("earnings")
                result, column_names, worked = new_Entry(cursor, variables)
                if worked: pretty_print(result, column_names) 
            elif keyword == "INSERT SPENDING":  
                variables.append("spendings")
                result, column_names, worked = new_Entry(cursor, variables)
                if worked: pretty_print(result, column_names)  
            elif keyword == "INSERT CATEGORY":
                worked, result, column_names = new_category_entry(cursor, variables)
                if worked: pretty_print(result, column_names)  
            elif keyword == "INSERT LIST":
                result, column_names = extract_rows_from_list(cursor, variables)
                print("Added rows:")
                pretty_print(result, column_names)
            # LIST: list the content from both tables 
            elif keyword == "LIST":  
                column_names, result = list_content(cursor, variables)
                pretty_print(result, column_names)  
            elif keyword == "LIST INCOME":
                column_names, result = list_content_income(cursor, variables)
                pretty_print(result, column_names)
            elif keyword == "LIST SPENDINGS":
                column_names, result = list_content_spending(cursor, variables)
                pretty_print(result, column_names)
            elif keyword == "LIST CATEGORYS":
                result, column_names = list_content_categorys(cursor)
                pretty_print(result, column_names)
            # UPDATE SPENDINGS : updates the values of a specified id
            elif keyword == "UPDATE SPENDINGS":
                id = variables[0].strip()
                name = variables[1].split("=")[-1].strip()
                category = variables[2].split("=")[-1].strip()
                amount = variables[3].split("=")[-1].strip()
                date = variables[4].split("=")[-1].strip()
                column_names, result = updateSpending(cursor,id,name,category,amount,date)
                pretty_print(result, column_names) 
            # REMOVE INCOME: removes a row from earnings
            elif keyword == "REMOVE INCOME":
                variables.append("earnings")
                column_names, result = remove_Entry(cursor, variables)
                pretty_print(result, column_names) 
            elif keyword == "REMOVE SPENDING":
                variables.append("spendings")
                column_names, result = remove_Entry(cursor, variables)
                pretty_print(result, column_names) 
            elif keyword == "REMOVE FILTER":
                active_filters.clear()
                print("Filters: None")
            elif keyword == "REMOVE CATEGORY":
                variables.append("categorys")
                column_names, result = remove_Entry(cursor, variables)
                pretty_print(result, column_names)
            elif keyword == "REMOVE ALL":
                drop_tables(cursor)
            # BALANCE: shows the current income/spendings balance
            elif keyword == "BALANCE":
                column_names, result = calculate_balance(cursor)
                print(f"Current Balance: {result[0]}")
            elif keyword == "BALANCE INCOME":
                column_names, result = calculate_balance_income(cursor)
                print(f"Current Balance: {result[0]}")
            elif keyword == "BALANCE SPENDINGS":
                column_names, result = calculate_balance_spendings(cursor)
                print(f"Current Balance: {result[0]}")
            # FILTER: month, amount, category
            elif keyword == "FILTER":
                variables.append("END")
                filters, added = addFilter(variables) 
                if added:
                    for filter in filters:
                        print(f"filter: {filter} was added succesfully")
                        active_filters.append(filter)
                        print(active_filters)
            # PRINT: Print each row to a file
            elif keyword == "PRINT":
                generated = print_to_file(cursor)
                if(generated):
                    print("Succesfully printed to file 'database_content.txt'")
                else:
                    print("The file was not fully created")
            # KEYWORDS: List all keywords with an example
            elif keyword == "KEYWORDS":
                print(f"""List of keywords:
                      INSERT INCOME: \"INSERT INCOME, name, category, cost, (date)\"
                      INSERT SPENDING: \"INSERT SPENDING, name, category, cost, (date)\"
                      INSERT CATEGORY: \"INSERT CATEGORY, name\"
                      INSERT LIST: \"INSERT LIST, file_name.txt\"
                      LIST: 
                      LIST INCOME: 
                      LIST SPENDINGS: 
                      LIST CATEGORYS: 
                      UPDATE SPENDING: \"UPDATE SPENDINGS, id, name = , category = , amount = ,date = \" | Leave blank to change nothing
                      REMOVE INCOME: \"REMOVE INCOME, id\"
                      REMOVE SPENDING: \"REMOVE SPENDING, id\"
                      REMOVE FILTER: 
                      REMOVE CATEGORY: \"REMOVE CATEGORY, id\"
                      REMOVE ALL: Deletes all Tables
                      BALANCE: Returns current account balance
                      BALANCE INCOME: Returns all income summed up
                      BALANCE SPENDINGS: Returns all spendings summed up
                      FILTER: \"FILTER, category = 'category name', amount </>/= 'amount', month = 'month'\"
                      PRINT: Prints each row of spendings/income to a file
                      KEYWORDS: Lists this list of possible Keywords
                      """)
            # EXITING: exit the application
            elif keyword == "EXIT":  
                print("Exiting...")
                break 
        except Exception as e:
            print(e) 
            continue

"""
UPDATE 
"""
def updateSpending(cursor, id, newName, newCategory, newAmount, newDate):
    updates = []
    params = []

    if newName != "":
        updates.append("name = ?")
        params.append(newName)
    if newCategory != "":
        updates.append("category = ?")
        params.append(newCategory)
    if newAmount != "":
        updates.append("amount = ?")
        params.append(newAmount)
    if newDate != "":
        updates.append("date = ?")
        params.append(newDate)

    if not updates:
        return  # Nothing to update

    query = f"""
            UPDATE spendings
            SET {', '.join(updates)}
            WHERE id = ?
            """
    params.append(id)

    cursor.execute(query, params)
    cursor.execute("SELECT * FROM spendings WHERE id = ?",(id,))
    result = cursor.fetchall()
    column_names = [description[0] for description in cursor.description]
    return column_names, result

"""
Filter März April Mai Juni Juli August September Oktober November Dezember
"""

def addFilter(variables):
    filters = []
    for filter in variables:
        filter.strip()
        if "month" in filter:
            new_filter = add_month_filter(filter)
            filters.extend(new_filter)
        elif "amount" in filter:
            new_filter = add_amount_filter(filter)
            filters.extend(new_filter)
        elif "category" in filter:
            new_filter = add_category_filter(filter)
            filters.extend(new_filter)
    return filters, filter.__len__() != 0

def add_month_filter(filter):
    new_filter = []
    parts = filter.split(" ") # month = march
    month = parts[-1]
    m = month_translator(month) # returns number btween 01 and 12
    new_filter.append(f"strftime('%m', date) = '{m}'")
    return new_filter

def add_amount_filter(filter):
    new_filter = []
    parts = filter.split(" ") # amount </=/> 10
    amount = parts[-1]
    equation = parts[-2]
    new_filter.append(f"amount {equation} {amount}")
    return new_filter

def add_category_filter(filter):
    new_filter = []
    parts = filter.split(" ") # category = food
    category = parts[-1]
    new_filter.append(f"category = '{category}'")
    return new_filter

"""
Listing Elements / Calculating Balance
"""

def calculate_balance_spendings(cursor):
    Query = "SELECT SUM(amount) as Balance FROM spendings"
    for filter in active_filters:
        if "WHERE" not in Query:
            Query += " WHERE"
        Query += f" {filter} AND"
    Query = Query.removesuffix(" AND")
    cursor.execute(Query)
    result = cursor.fetchall()
    column_names = [description[0] for description in cursor.description]
    return column_names, result

def calculate_balance_income(cursor):
    Query = "SELECT SUM(amount) as Balance FROM earnings"
    for filter in active_filters:
        if "WHERE" not in Query:
            Query += " WHERE"
        Query += f" {filter} AND"
    Query = Query.removesuffix(" AND")
    cursor.execute(Query)
    result = cursor.fetchall()
    column_names = [description[0] for description in cursor.description]
    return column_names, result

def calculate_balance(cursor):
    Query = "SELECT SUM(amount) as Balance FROM " \
    "(SELECT * FROM spendings UNION ALL SELECT * FROM earnings)"
    for filter in active_filters:
        if "WHERE" not in Query:
            Query += " WHERE"
        Query += f" {filter} AND"
    Query = Query.removesuffix(" AND")
    cursor.execute(Query)
    result = cursor.fetchall()
    column_names = [description[0] for description in cursor.description]
    return column_names, result

def list_content(cursor, variables):
    # Return all entries in order to their time stamp
    if not variables:
        Query = "SELECT * FROM (SELECT * FROM spendings UNION ALL SELECT * FROM earnings) AS Transactions"
        for filter in active_filters:
            if "WHERE" not in Query:
                Query += " WHERE"
            Query += f" {filter} AND"
        Query = Query.removesuffix(" AND")
        Query += " ORDER BY date"
        cursor.execute(Query)
        result = cursor.fetchall()
        column_names = [description[0] for description in cursor.description]
        return column_names, result

def list_content_income(cursor, variables):
    # Return all entries in order to their time stamp
    if not variables:
        Query = "SELECT * FROM earnings"
        for filter in active_filters:
            if "WHERE" not in Query:
                Query += " WHERE"
            Query += f" {filter} AND"
        Query = Query.removesuffix(" AND")
        Query += " ORDER BY date"
        cursor.execute(Query)
        result = cursor.fetchall()
        column_names = [description[0] for description in cursor.description]
        return column_names, result

def list_content_spending(cursor, variables):
    # Return all entries in order to their time stamp
    if not variables:
        Query = "SELECT * FROM spendings"
        for filter in active_filters:
            if "WHERE" not in Query:
                Query += " WHERE"
            Query += f" {filter} AND"
        Query = Query.removesuffix(" AND")
        Query += " ORDER BY date"
        cursor.execute(Query)
        result = cursor.fetchall()
        column_names = [description[0] for description in cursor.description]
        return column_names, result

def list_content_categorys(cursor):
    Query = """
        SELECT *
        FROM categorys
    """
    cursor.execute(Query)
    result = cursor.fetchall()
    column_names = [description[0] for description in cursor.description]
    return result, column_names

"""
Adding/removing elements
"""

def remove_Entry(cursor, variables):
    *id, table = variables
    result = []
    column_names = []
    for entry in id:
        entry = entry.strip()
        try:
            cursor.execute(f"""
                            SELECT *
                            FROM {table}
                            WHERE id == {entry} 
            """)
            result.extend(cursor.fetchall())
            column_names = [description[0] for description in cursor.description]
            cursor.execute(f"""
                            DELETE
                            FROM {table}
                            WHERE id == {entry} 
            """)
        except Exception as e:
            return f"Error removing entry: {str(e)}"
    cursor.connection.commit()
    
    return column_names, result

def new_Entry(cursor, variables):
    # Extract table, name, cost, category, and month from keyword
    try:
        name = variables[0].strip()
        category = variables[1].strip()
        cost = float(variables[2].strip())
        date = variables[3].strip()
        table = variables[-1].strip()
        if table == "spendings" and cost > 0:
            cost = cost*-1

        # category check
        addCategory = False
        cursor.execute("SELECT COUNT(*) FROM categorys WHERE name = ?", (category,))
        count = cursor.fetchone()[0]
        if count == 0:
            answer = input(f"The category {category} does not yet exist. Do you want to create it? y/n").upper()
            if answer == "Y" or answer == "":
                list = []
                list.append(category)
                new_category_entry(cursor, list)
            elif answer == "N":
                # This part will be redundant once the hamming distance is implemented
                category = input(f"Input the category name that it will be asociated with:").upper()
            
        date_to_insert = date if is_valid_date(date) else "CURRENT_TIMESTAMP"

        # Insert the new entry into the appropriate table (spendings or earnings)
        if date_to_insert == "CURRENT_TIMESTAMP":
            cursor.execute(f"INSERT INTO {table} (name, category, amount, date) VALUES (?, ?, ?, CURRENT_TIMESTAMP)", 
                   (name, category, cost))
        else:
            cursor.execute(f"INSERT INTO {table} (name, category, amount, date) VALUES (?, ?, ?, ?)", 
                   (name, category, cost, date_to_insert))
        

        cursor.connection.commit()  # Save changes to the database
        last_inserted_id = cursor.lastrowid
        cursor.execute(f"""
                       SELECT *
                       FROM {table}
                       WHERE id == {last_inserted_id}
                        """)
        result = cursor.fetchall()
        column_names = [description[0] for description in cursor.description]
        return result, column_names, True

    except Exception as e:
        return f"Error adding new entry: {str(e)}"

def drop_tables(cursor):
    cursor.execute("DROP TABLE IF EXISTS spendings;")
    cursor.execute("DROP TABLE IF EXISTS earnings;")
    cursor.execute("DROP TABLE IF EXISTS categorys;")
    create_tables(cursor)

def new_category_entry(cursor, variables):
    try:
        name = variables[0].strip()
        cursor.execute("SELECT COUNT(*) FROM categorys WHERE name = ?", (name,))
        count = cursor.fetchone()[0]
        if count > 0:
            print (f"Error: Category with name '{name}' already exists.")
            return False, None, None
        else:
            cursor.execute("INSERT INTO categorys (name) VALUES (?)", (name,))
            cursor.connection.commit() 
            last_inserted_id = cursor.lastrowid
            cursor.execute(f"SELECT * FROM categorys WHERE id == {last_inserted_id}")
            result = cursor.fetchall()
            column_names = [description[0] for description in cursor.description]
            return True, result, column_names
    except Exception as e:
        print (f"Error adding new entry: {str(e)}")
        return False, None, None 


"""
Helper Methods
"""

def print_to_file(cursor):
    try:
        Query = """
            SELECT name,category,amount,date 
            FROM spendings
        """
        cursor.execute(Query)
        spendings = cursor.fetchall()

        Query = """
            SELECT name,category,amount,date 
            FROM earnings
        """ 
        cursor.execute(Query)
        earnings = cursor.fetchall()

        with open("database_content.txt", "w+") as file:
            file.write("### Spendings Section ###\n")
            column_widths = [max(len(str(item)) for item in column) for column in zip(*spendings)]
            for row in spendings:
                line = ' , '.join(f"{str(item).ljust(width)}" for item, width in zip(row, column_widths))
                file.write(line + ",spendings\n")
            file.write("\n") 
            file.write("### Earnings Section ###\n")
            column_widths_earnings = [max(len(str(item)) for item in column) for column in zip(*earnings)]
            for row in earnings:
                line = ' , '.join(f"{str(item).ljust(width)}" for item, width in zip(row, column_widths_earnings))
                file.write(line + ",earnings\n")
            file.write("\n")

        return True
    except Exception as e:
        print(e)
        return False

def extract_rows_from_list(cursor, variables):
    filename = (variables[0].strip()) 
    result = []
    colum_names = None
    try:
        with open (filename, "r") as file:
            for line in file:
                try:
                    if line.__contains__("#") or not line.strip():
                        continue
                    parts = line.split(",")
                    res, extracted_colum_names, worked = new_Entry(cursor, parts)
                    if colum_names == None: colum_names = extracted_colum_names
                    if worked: result.extend(res)
                except:
                    print(f"Error with row: {line}")
                    continue
        file.close()
        return result, colum_names
    except:
        print(f"The file {filename} does not exist")

def month_translator(month):
    try:
        # Convert month name (e.g., "JANUARY") to a two-digit number (e.g., "01")
        return datetime.strptime(month.strip(), "%B").strftime("%m")
    except ValueError:
        # Return an error message if the month name is invalid
        return "Invalid month name. Please use full month name (e.g., January)."

def pretty_print(list, column_names):
    column_names = [col if col != 'name' else 'name' for col in column_names]
    header = f""
    for column in column_names:
        header += f"{column:<20} "
    print(header)
    print("-" * len(header))

    for item in list: 
        row = ""
        for column in item:
            if isinstance(column, str):
                column = column[:20]
            row += f"{column:<20}"
        print(row)

def is_valid_date(date_str):
    try:
        # Try to parse the date to see if it's valid (you can change the format to match your needs)
        datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")  # Example format: '2025-03-16 14:30:00'
        return True
    except ValueError:
        return False
"""
Basic Setup for the DB. 
"""

def create_tables(cursor):
    # Create "spendings" table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS spendings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP        
        )
    """)

    # Create "earnings" table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS earnings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create "Category" table | This table makes sure, the added item is one of the existing categories
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categorys (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
        )
    """)

# Ensure that the main method is executed when the script is run
if __name__ == "__main__":
    main()