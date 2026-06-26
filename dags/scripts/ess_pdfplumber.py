"""
This module is used to full Scrap and ETL on the five reportd datasets from ESS.
Every time it runs it checks for the last updated report year and month from the database and 
web scrap the next data. By defalut the year and month, PDF report abailabe in ESS web site is 
starting from October 2017 EFY, which is 2024, 11.

"""
import calendar

import pdfplumber

import requests
from io import BytesIO
import pandas as pd
import numpy as np
import re

def getStartingMonth(month_years):
    for month_year in month_years:
        if month_year is not None and isinstance(month_year, str):
            first_word = month_year.split()[0].strip(",.?!:;\"'")
            # 2. Generate a lowercased set of full and abbreviated month names
            # calendar.month_name contains ['', 'January', 'February', ...]
            # calendar.month_abbr contains ['', 'Jan', 'Feb', ...]
            months = {m.lower() for m in list(calendar.month_name) + list(calendar.month_abbr) if m}
                
            # 3. Check if the extracted word matches any month
            if first_word.lower() in months:
                return first_word
    return None

def extract_table(year,month,page,col_start,snap_tolerance=10,join_tolerance=5,index=0,edge_min_length=50):

    custom_settings = {
        "vertical_strategy": "lines",     # Options: "lines", "lines_strict", "text", "explicit"
        "horizontal_strategy": "lines",   # Options: "lines", "lines_strict", "text", "explicit"
        "snap_tolerance": snap_tolerance,              # Joins lines that are near each other (in points)
        "join_tolerance": join_tolerance,              # Connects line segments with small gaps
        "edge_min_length": edge_min_length,            # Minimum length of a line to consider it an edge
    }
    table = page.extract_table(table_settings=custom_settings)
    if table:
        valid_rows = [row for row in table if any(val is not None for val in row)]
        if valid_rows:
           # print("Table-1 is not blank! Data found.")
            header_index = 0
            for i, t in enumerate(table):
                if t[0]==col_start:
                   # print("Header found at index:", i)
                   # print(t)
                    header_index = i
                    break
            cols_name=[{"month_year","general", "food",  "non_food","year","month"},
                       {"cpi_items", "weight","year_on_year", "month_to_month","year","month"},
                       {"data_month",  "month_to_month","year","month"},
                       {"data_month",  "moving_average_overall_cpi","moving_average_overall_inflation","year","month"},
                       {"data_month","moving_average_food_inflation","moving_average_non_food_inflation","year","month"}]        
            
            #new_row = pd.DataFrame(table[header_index+1:], columns=list(cols_name[index]))
            
            new_row = pd.DataFrame(table[header_index+1:], columns=list(table[header_index]))
            #for col in new_row.columns:
            #    if col is None:
            #        print(f"Table '{index}' Column '{col}' is None. Dropping this column.")
            #        new_row = new_row.drop(columns=[col])

            new_row = new_row.drop(columns=[None], errors='ignore')  # Drop the None column if it exists
            new_row.replace(r'^\s*$', np.nan, regex=True, inplace=True)
            new_row = new_row.dropna(how='all')
            new_row.reset_index(drop=True, inplace=True)

            new_row["year"] = year
            new_row["month"] = month

           # print(new_row)

          #  print(f"Length of new_row {len(new_row)}")
            for i in range(len(new_row)-1):
          #      print(f"new_row[{i}] \n {new_row.loc[i]}")

                if(index == 0):
                    if(new_row.loc[i,'General'] is not None and new_row.loc[i,'Food'] is not None and new_row.loc[i,'Non-Food'] is not None):
                        #new_row.loc[2,'month_year'] = new_row.loc[2,'month_year'].split("\n")[1]
                        if(not new_row.loc[i,'General'].isnumeric()):
                            print(new_row.loc[i,'General'])
                            match = re.search(r'\d+\.\d+', new_row.loc[i,'General'])
                            if match:
                                new_row.loc[i,'General'] = float(match.group(0))
                            else:
                                new_row.loc[i,'General'] = None
                        if(not new_row.loc[i,'Food'].isnumeric()):
                            match = re.search(r'\d+\.\d+', new_row.loc[i,'Food'])
                            if match:
                                new_row.loc[i,'Food'] = float(match.group(0))
                            else:
                                new_row.loc[i,'Food'] = None
                        if(not new_row.loc[i,'Non-Food'].isnumeric()):
                            match = re.search(r'\d+\.\d+', new_row.loc[i,'Non-Food'])
                            if match:
                                new_row.loc[i,'Non-Food'] = float(match.group(0))
                            else:
                                new_row.loc[i,'Non-Food'] = None

            if(index == 0):                
                new_row = new_row.rename(columns={"Month/Year": "month_year","General": "general", "Food": "food", "Non-Food": "non_food"})
                # check if the month_year column contains the month and year in the format "Month Year" 
                # format to check "StartingMonth EFYyyyy - June EFYyyyy"
                
                month_years = new_row.loc[0:8,'month_year']
                print(f"Original month_year value: {month_years}")
                starting_month = getStartingMonth(month_years)
                print(starting_month)
                #Find starting and years in the month_year column
                pattern = r"\d{4}"
                starting_year=None
                for m in month_years:
                    starting_year = re.findall(pattern,month_years[0])
                    if starting_year is not None:
                        break
                #recreate the month_year column
                for index, my in month_years.items():
                    s_year = int(starting_year[0])+index
                    e_year = int(starting_year[1])+index
                    month_years[index] = f"{starting_month} EFY{s_year} - June EFY{e_year}"
                
                new_row.loc[0:8,'month_year'] = month_years
                
                print(f"final clean table-1 {new_row}")
               
            if(index == 1): 
                new_row = new_row.rename(columns={new_row.columns[0]: "cpi_items",new_row.columns[3]: "month_to_month", new_row.columns[1]: "weight", new_row.columns[2]: "year_on_year"})
                #new_row.columns = cols_name[1]
            if(index == 2): 
                #new_row.columns = cols_name[2]
                new_row = new_row.rename(columns={new_row.columns[0]: "data_month",new_row.columns[1]: "month_to_month"})
               # print(new_row)
            if(index == 3): 
                
                new_row = new_row.rename(columns={new_row.columns[0]: "data_month",new_row.columns[1]: "moving_average_overall_cpi",new_row.columns[2]:"moving_average_overall_inflation"})
                #print(new_row)
            if(index == 4): 
               
               # new_row.columns = cols_name[4]
                new_row = new_row.rename(columns={new_row.columns[0]: "data_month", new_row.columns[1]: "moving_average_food_inflation", new_row.columns[2]: "moving_average_non_food_inflation"})

               # new_row = new_row.loc[:, ['year','month','data_month', 'moving_average_food_inflation','moving_average_non_food_inflation']]
               # print(new_row)
            print(f"Returned row:\n{new_row}")
            return new_row
        else:
            print("Table contains only empty cells.")
    else:
        print("No table was detected on the page.")

def extract_all_text_from_url(year,month,url):
    print(f"extract_all_text_from_url - {url}")
    # Fetch the PDF content from the URL
    response = requests.get(url)
    #global month=month, year=year

    # Ensure the request was successful
    if response.status_code == 200:
        # Load the PDF bytes into memory
        with BytesIO(response.content) as f:
            all_text = ""
            df_list = []
            # Open the PDF file safely
            with pdfplumber.open(f) as pdf:
                # Loop through each page object in the PDF
                table1 = extract_table(year,month,pdf.pages[1], "Month/Year",10,5,0)  # Extract table from the first page
                print(f"call back table-1\n{table1}")
                table2 = extract_table(year,month,pdf.pages[3], "CPI Items",5,5,1)  # Extract table from the second page
                df_list.append(table1)  # Append the extracted table to the list
                df_list.append(table2)  # Append the extracted table to the list
                df_list.append(extract_table(year,month,pdf.pages[4], "Month",5,5,2))  # Extract table from the second page
                df_list.append(extract_table(year,month,pdf.pages[6], "Month",3,30,3))  # Extract table from the fourth page
                df_list.append(extract_table(year,month,pdf.pages[7], "Month",5,5,4))
            return df_list
    else:
        print(f"Failed to retrieve PDF. Status Code: {response.status_code}")

def getDataset(index):
    global document_text
    return document_text[index]

"""
# Usage
url_03 = "https://ess.gov.et/wp-content/uploads/2026/03/1.inflation-reportfeb-efy-2018-final.pdf"
url_04 = "https://ess.gov.et/wp-content/uploads/2026/04/1.inflation-report-march-efy-2018-final.pdf"
url_05 = "https://ess.gov.et/wp-content/uploads/2026/05/inflation-report-april-efy-2018.pdf"


url_2025_01 = "https://ess.gov.et/wp-content/uploads/2025/01/1.inflation-report-dec-efy-2017-final-1.pdf"

year = 2025
month = 1
document_text = extract_all_text_from_url(year,month,url_2025_01)
print(f"Extracted {len(document_text)} tables from the PDF.")
for i, df in enumerate(document_text):
    print(f"============================ Table {i+1} preview =====================")
    print(df.dtypes)
    print(f"============================ End of Table {i+1} preview ===============\n")



def extract_all_text(pdf_path):
    all_text = ""
    # Open the PDF file safely
    with pdfplumber.open(pdf_path,"r") as pdf:
        # Loop through each page object in the PDF
        for page in pdf.pages:
            text = page.extract_text()
            if text:  # Ensure the page is not empty
                all_text += text + "\n"
    return all_text

# Usage
#document_text = extract_all_text("inflation-report-april-efy-2018.pdf")
#print(document_text)



"""