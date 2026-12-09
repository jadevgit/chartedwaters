import pandas as pd 
from matplotlib import pyplot as plt
from pathlib import Path

def importCSV():
    folder_path = Path("./src/data")
    csv_files = list(folder_path.glob("*.csv"))
        
    df = {file_path.stem: pd.read_csv(file_path) for file_path in csv_files}
    return df

def checkdata(dfs):
    cleaned_dfs = {}
    for key, value in dfs.items():
        df_copy = value.copy()
        
        df_copy = df_copy.drop_duplicates() 
        
        if 'Date' in df_copy.columns:
            df_copy['Date'] = pd.to_datetime(df_copy['Date'], format='mixed', errors='coerce')
            
        df_copy = df_copy.drop_duplicates(subset=['Date'])
        df_copy['Identifier'] = key # Storing filename stem as identifier
        df_copy['Price'] = df_copy.iloc[:,1]
        df_copy['Price'] = (
        df_copy.iloc[:, 1]
            .astype(str)
            .str.replace(r'[$,£,]', '', regex=True)  # Strips currency symbols and commas
        )
        df_copy['Price'] = pd.to_numeric(df_copy['Price'], errors='coerce')
        df_copy = df_copy.dropna(subset=['Date', 'Price'])  # Drops any rows where Price wasn't a valid number
        df_copy['Date'] = pd.to_datetime(df_copy['Date'])
        df_copy = df_copy.drop(columns=df_copy.columns[1])                                
        df_copy = df_copy.dropna() # N/A Check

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
            case 5: break


def summary_stat():
    tickets = view_stock_tickets(0)
    choice = menu("Select stock to view", *tickets,"All")
    df = pd.read_csv("src/merged.csv", parse_dates=['Date'])
    t = menu("Select statistic to view","Mean Price of Stock","Number of Trading Days","Calculate standard deviation",t=2) 
    match t:

        case 1:
            try:
                usr_start_date = input("Enter the start date in YYYY-MM-DD format: ")
                usr_start_date = pd.to_datetime(usr_start_date, format="%Y-%m-%d")
                usr_end_date = input("Enter the end date in YYYY-MM-DD format: ")
                usr_end_date = pd.to_datetime(usr_end_date, format="%Y-%m-%d")
 
            except Exception as e:
                print(e)

            except ValueError:
                print("Enter correct dates in the specified format")
               
            if choice == "All":
                mask = (df['Date'].between(usr_start_date,usr_end_date))
                the_mean = df.loc[mask,'Price'].mean()
            else:
                 mask = (df['Identifier'] == choice) & (df['Date'].between(usr_start_date,usr_end_date))
                 the_mean = df.loc[mask,'Price'].mean()
            print(f"The mean over the period {usr_start_date} - {usr_end_date} is {the_mean} ")

        case 2:
            try:
                usr_start_date = input("Enter the start date in YYYY-MM-DD format: ")
                usr_start_date = pd.to_datetime(usr_start_date, format="%Y-%m-%d")
                usr_end_date = input("Enter the end date in YYYY-MM-DD format: ")
                usr_end_date = pd.to_datetime(usr_end_date, format="%Y-%m-%d")
 
            except Exception as e:
                print(e)

            except ValueError:
                print("Enter correct dates in the specified format")
             
            mask = (df['Identifier'] == choice) & (df['Date'].between(usr_start_date,usr_end_date))
            trading_days=df.loc[mask,'Date'].dt.date.nunique() # Strips off any time, then counts the number of unique Identifiers

            print(f"There were {trading_days} trading days for your selected stock over the period {usr_start_date} - {usr_end_date}. ")
        
        case 3:
            try:
                usr_start_date = input("Enter the start date in YYYY-MM-DD format: ")
                usr_start_date = pd.to_datetime(usr_start_date, format="%Y-%m-%d")
                usr_end_date = input("Enter the end date in YYYY-MM-DD format: ")
                usr_end_date = pd.to_datetime(usr_end_date, format="%Y-%m-%d")
 
            except Exception as e:
                print(e)

            except ValueError:
                print("Enter correct dates in the specified format")
             
            mask = (df['Identifier'] == choice) & (df['Date'].between(usr_start_date,usr_end_date))
            pstd = df.loc[mask,'Price'].std(ddof=0)

            print(f"The standard deviation for {usr_start_date} - {usr_end_date} is {pstd} ")
        


def price_over_time():
    tickets = view_stock_tickets(0)
    choice = menu("Select stock to view", *tickets)

    u_cleandf = pd.read_csv("src/merged.csv",parse_dates=['Date']).sort_values('Date')

    usr_start_date = pd.to_datetime(input("Enter the start date in YYYY-MM-DD format: "),format="%Y-%m-%d")
    usr_end_date = pd.to_datetime(input("Enter the end date in YYYY-MM-DD format: "),format="%Y-%m-%d")

    mask = (u_cleandf['Identifier'] == choice) & (u_cleandf['Date'].between(usr_start_date,usr_end_date))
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



def quit():
    print("Thank you for using the stock analysis program")
    exit()

def main():
    dfs = importCSV()
    if not dfs:
        return
        
    clean_dfs = checkdata(dfs)
    print(clean_dfs)
    merge_dfs = mergedata(clean_dfs)
    if not merge_dfs.empty:
        merge_dfs.to_csv("src/merged.csv", index=False)
    
    while True:
        usr_choice = menu("Stock Analytics Menu","View available stocks","Explore and Visualise stock data","Exit",t=2)
        match usr_choice:
            case 1: view_stock_tickets()
            case 2: visualise()
            case 3: quit()
if __name__ == "__main__":
    main()
