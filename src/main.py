import pandas as pd 
from matplotlib import pyplot as plt
from pathlib import Path
import numpy as np

def importCSV():
    folder_path = Path("./src/data")
    csv_files = list(folder_path.glob("*.csv"))
        
    df = {file_path.stem: pd.read_csv(file_path) for file_path in csv_files}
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
        except:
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
        except:
            print("Sorry, you did not enter a valid date")
            flag = True
        else:
            flag = False
    
    return end_date


def checkdata(dfs):
    cleaned_dfs = {}
    for key, value in dfs.items():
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
        df_copy = df_copy.dropna(subset=['Date', 'Price'])       df_copy = df_copy.drop(columns=df_copy.columns[1])                                
        df_copy = df_copy[df_copy['Price']>0.0] # Fixes issue of negative items not being removed
        df_copy = df_copy[df_copy['Price']<100000.0] # Fixes issue of negative items not being removed
        df_copy = df_copy.drop_duplicates(subset=['Date'])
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
            if choice in range(1, len(options) + 1):
                if t == 1:
                    return options[choice - 1]
                else:
                    return choice
        except ValueError:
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
    usr_start_date = get_start_date(df)
    usr_end_date = get_end_date(df)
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
    match t:

        case 1:
            usr_start_date = get_start_date(df)
            usr_end_date = get_end_date(df)
               
            mask = (df['Date'].between(usr_start_date,usr_end_date))
            the_mean = df.loc[mask,'Price'].mean()
            print(f"The mean over the period {usr_start_date} - {usr_end_date} is {the_mean} ")

        case 2:
            usr_start_date = get_start_date(df)
            usr_end_date = get_end_date(df)
               
            mask = (df['Date'].between(usr_start_date,usr_end_date))
            trading_days=df.loc[mask,'Date'].dt.date.nunique() # Strips off any time, then counts the number of unique Identifiers

            print(f"There were {trading_days} trading days for your selected stock over the period {usr_start_date} - {usr_end_date}. ")
        
        case 3:
            usr_start_date = get_start_date(df)
            usr_end_date = get_end_date(df)
               
            mask = (df['Date'].between(usr_start_date,usr_end_date))
            pstd = df.loc[mask,'Price'].std(ddof=0)

            print(f"The standard deviation for {usr_start_date} - {usr_end_date} is {pstd} ")
        


def price_over_time():
    tickets = view_stock_tickets(0)
    choice = menu("Select stock to view", *tickets,"All")

    u_cleandf = pd.read_csv("src/merged.csv",parse_dates=['Date']).sort_values('Date')

    usr_start_date = get_start_date(u_cleandf)
    usr_end_date = get_end_date(u_cleandf)
    
    if choice != "All":
        mask = (u_cleandf['Identifier'] == choice) & (u_cleandf['Date'].between(usr_start_date,usr_end_date))
    else:
        mask = (u_cleandf['Date'].between(usr_start_date,usr_end_date))
    dates = u_cleandf.loc[mask,'Date']
    prices = u_cleandf.loc[mask,'Price']
    ident = u_cleandf.loc[mask, 'Identifier']

    plt.figure(figsize=(10,5))
    plt.plot(dates,prices,label=choice, color='blue')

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
    usr_start_date = get_start_date(stats)
    usr_end_date = get_end_date(stats)

    stats["Returns"] = stats["Price"].pct_change()
    window = int(input("Please enter the window you would like to use (trading days): "))
    trading_days = (usr_end_date - usr_start_date).days

    stats["Rolling_Vol"] = stats["Returns"].rolling(window=window).std() * np.sqrt(trading_days)
    mask = (df['Date'].between(usr_start_date,usr_end_date))
    stats = stats.loc[mask]
    fix,ax = plt.subplots(figsize=(10,5))

    ax.plot(stats["Date"],stats["Rolling_Vol"],linewidth=1.8,color="Blue",label=f"{window} day Rolling Volatility")

    ax.set_title(f"{window} day rolling volatility",fontweight="bold")
    ax.set_ylabel("Volatility")
    ax.set_xlabel("Date")
    ax.grid(True)
    ax.legend()

    plt.tight_layout()
    plt.show()




def quit():
    print("Thank you for using the stock analysis program")
    exit()

def main():
    dfs = importCSV()
    if not dfs:
        print("No CSV files found in src/data")
        return

    merge_dfs = mergedata(checkdata(dfs))
    if merge_dfs.empty:
        print("No valid rows left after cleaning")
        return
    merge_dfs.to_csv("src/merged.csv", index=False)   dfs = importCSV()
    while True:
        try:
            choice = int(input(f"Please choose an option from the list (1-{len(options)}): "))
        except ValueError:
            choice = 0
        if 1 <= choice <= len(options):
            return options[choice - 1] if t == 1 else choice
        print(f"Please enter a valid number! (1-{len(options)})")   
if __name__ == "__main__":
    main()
