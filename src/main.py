import pandas as pd 
from matplotlib import pyplot as plt
from pathlib import Path
import numpy as np

def importCSV():
    folder_path = Path("./src/data")
    csv_files = list(folder_path.glob("*.csv"))
        
    df = {}
    for file_path in csv_files:
        try:
            df[file_path.stem] = pd.read_csv(file_path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
            print(f"Skipping {file_path.name}: file could not be read")
    return df



#Converts to a date to check data entry is in correct format and then returns it as a string
def get_start_date(df):
    
    flag = True
    
    while flag:
        start_date = input('Please enter start date for your time range (YYYY-MM-DD) : ')
        
        if not start_date:
            return df["Date"].min()

        try:
           start_date = pd.to_datetime(start_date,format="%Y-%m-%d")
        except ValueError:
            print("Sorry, you did not enter a valid date")
            flag = True
        else:
            flag = False
    
    return start_date

#Gets user input of end of date range
#Converts to a date to check data entry is in correct format and then returns it as a string
def get_end_date(df):
    
    flag = True
    
    while flag:
        end_date = input('Please enter end date for your time range (YYYY-MM-DD) : ')

        if not end_date:
            return df["Date"].max()

        try:
           end_date = pd.to_datetime(end_date, format="%Y-%m-%d")
        except ValueError:
            print("Sorry, you did not enter a valid date")
            flag = True
        else:
            flag = False
    
    return end_date

def get_date_range(df):
    while True:
        start = get_start_date(df)
        end = get_end_date(df)
        if df["Date"].between(start, end).any():
            return start, end
        print("No data in that range (check the start is before the end)")

def checkdata(dfs):
    cleaned_dfs = {}
    for key, value in dfs.items():
        if len(value.columns) < 2 or value.columns[0] != 'Date':
            print(f"Skipping {key}: expected Date and price columns")
            continue

        df_copy = value.copy()
        
        df_copy = df_copy.drop_duplicates() 
        
        if 'Date' in df_copy.columns:
            df_copy['Date'] = pd.to_datetime(df_copy['Date'], format='mixed', errors='coerce')
            
        df_copy['Identifier'] = key # Storing filename stem as identifier
        df_copy['Date'] = pd.to_datetime(df_copy['Date'])
        price_col = df_copy.columns[1]
        df_copy['Price'] = pd.to_numeric(
            df_copy[price_col].astype(str).str.replace(r'[$£,]', '', regex=True),
            errors='coerce')
        if price_col != 'Price':
            df_copy = df_copy.drop(columns=price_col)
        df_copy = df_copy.dropna(subset=['Date', 'Price'])       
        df_copy = df_copy[df_copy['Price']>0.0] # Fixes issue of negative items not being removed
        df_copy = df_copy[df_copy['Price']<100000.0] # Fixes issue of negative items not being removed
        df_copy = df_copy.drop_duplicates(subset=['Date']).sort_values('Date')
        cleaned_dfs[key] = df_copy
        
    return cleaned_dfs

def mergedata(df_dict):
    if not df_dict:
        return pd.DataFrame()
    mdf = list(df_dict.values())
    return pd.concat(mdf, ignore_index=True)


def menu(question, *options, t=1):
    print(f"\n{question}")

    for index, option in enumerate(options, start=1):
        print(f"{index}. {option}")

    while True:
        try:
            choice = int(input(f"Please choose an option from the list (1-{len(options)}): "))
        except ValueError:
            choice = 0
        if 1 <= choice <= len(options):
            return options[choice - 1] if t == 1 else choice
        print(f"Please enter a valid number! (1-{len(options)})")

def view_stock_tickets(v=1):
    tks = []
    mdf = pd.read_csv("src/merged.csv",usecols=['Identifier'])  # Usecols is used to not import the entire 
                                                                # df when we are only looking for the stock names.
    if v:
        print("\nStock Identifiers: ")
        for ticket in mdf['Identifier'].unique():
            print(ticket)
        else:
            tks.append(ticket)
    else:
        for ticket in mdf['Identifier'].unique():
            tks.append(ticket)
        return tks

def visualise():
    while True:
        usr_choice = menu("Stock Analysis Menu","Summary Statistics","Plot price over time","Plot rolling volatility","Compare multiple stocks","Return to menu",t=2)
        match usr_choice:
            case 1: summary_stat()
            case 2: price_over_time()
            case 3: plot_rolling_volatility()
            case 4: compare_stocks()
            case 5: break

def compare_stocks():
    df = pd.read_csv("src/merged.csv",parse_dates=['Date']).sort_values('Date')
    usr_start_date, usr_end_date = get_date_range(df)
    df = df[df["Date"].between(usr_start_date, usr_end_date)]

    names = []
    averages = []

    print(f"\nMean daily return from {usr_start_date.date()} to {usr_end_date.date()}")
    for name, group in df.groupby("Identifier"):
        returns = group["Price"].pct_change().dropna()

        average = returns.mean() * 100
        print(f"{name}: {average:.3f}%")
        names.append(name)
        averages.append(average)

    plt.figure(figsize=(10,5))
    plt.bar(names, averages)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.title("Mean daily return by stock")
    plt.xlabel("Stock")
    plt.ylabel("Mean daily return (%)")
    plt.tight_layout()
    plt.show()

def summary_stat():
    tickets = view_stock_tickets(0)
    choice = menu("Select stock to view", *tickets,"All")
    df = pd.read_csv("src/merged.csv", parse_dates=['Date'])
    if choice != "All":
        df = df.loc[df["Identifier"]==choice]
    t = menu("Select statistic to view","Mean Price of Stock","Number of Trading Days","Calculate standard deviation",t=2) 
    usr_start_date, usr_end_date = get_date_range(df)
    df = df[df["Date"].between(usr_start_date, usr_end_date)]

    print(f"\nPeriod: {usr_start_date.date()} to {usr_end_date.date()}")
    for name, group in df.groupby("Identifier"):
        match t:
            case 1: print(f"{name} mean price: {group['Price'].mean():.2f}")
            case 2: print(f"{name} trading days: {group['Date'].dt.date.nunique()}")
            case 3: print(f"{name} standard deviation: {group['Price'].std(ddof=0):.2f}")


def price_over_time():
    tickets = view_stock_tickets(0)
    choice = menu("Select stock to view", *tickets,"All")
    df = pd.read_csv("src/merged.csv", parse_dates=['Date']).sort_values('Date')
    if choice != "All":
        df = df[df["Identifier"] == choice]

    usr_start_date, usr_end_date = get_date_range(df)
    df = df[df["Date"].between(usr_start_date, usr_end_date)]

    plt.figure(figsize=(10,5))
    for name, group in df.groupby("Identifier"):
        plt.plot(group["Date"], group["Price"], label=name)

    plt.title(f"{choice} price over time")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

def plot_rolling_volatility():
    tickets = view_stock_tickets(0)
    choice = menu("Select stock to view", *tickets,"All")
    df = pd.read_csv("src/merged.csv", parse_dates=['Date'])
    if choice != "All":
        df = df.loc[df["Identifier"]==choice]

    stats = df.copy()
    usr_start_date, usr_end_date = get_date_range(stats)

    stats["Returns"] = stats.groupby("Identifier")["Price"].pct_change()
    while True:
        try:
            window = int(input("Please enter the window you would like to use (trading days): "))
        except ValueError:
            window = 0
        if window >= 2:
            break
        print("Window must be a whole number of at least 2")
    stats["Rolling_Vol"] = stats.groupby("Identifier")["Returns"].transform(
        lambda r: r.rolling(window).std()) * np.sqrt(252)

    #stats["Rolling_Vol"] = stats.groupby("Identifier")["Returns"].transform(
     #   lambda r: r.rolling(window).std()) * np.sqrt(trading_days)
    stats = stats[stats["Date"].between(usr_start_date, usr_end_date)]

    fig, ax = plt.subplots(figsize=(10,5))
    for name, group in stats.groupby("Identifier"):
        ax.plot(group["Date"], group["Rolling_Vol"], linewidth=1.8, label=name)

    ax.set_title(f"{window} day rolling volatility",fontweight="bold")
    ax.set_ylabel("Volatility")
    ax.set_xlabel("Date")
    ax.grid(True)
    ax.legend()

    plt.tight_layout()
    plt.show()





def main():
    dfs = importCSV()
    if not dfs:
        print("No CSV files found in src/data")
        return

    merge_dfs = mergedata(checkdata(dfs))
    if merge_dfs.empty:
        print("No valid rows left after cleaning")
        return
    merge_dfs.to_csv("src/merged.csv", index=False)

    while True:
        usr_choice = menu("Stock Analytics Menu","View available stocks","Explore and Visualise stock data","Exit",t=2)
        match usr_choice:
            case 1: view_stock_tickets()
            case 2: visualise()
            case 3:
                print("Thank you for using the stock analysis program")
                break
if __name__ == "__main__":
    main()
