import requests
from bs4 import BeautifulSoup
import pandas as pd



# 1. Fetch the target webpage
url = "https://ess.gov.et/wp-content/uploads/"
response = requests.get(url)

# 2. Parse the HTML content using Python's built-in parser
soup = BeautifulSoup(response.text, "html.parser")
#print(soup.prettify())
inflationReportPdfs = pd.DataFrame()

def get_pdf_links(year_url,month_url):
    global inflationReportPdfs
   # print(f"Fetching PDF links from {year_url}...{month_url}...")
    response = requests.get(url+year_url+month_url)
    soup = BeautifulSoup(response.text, "html.parser")
    pdf_links = soup.find_all("a")
    for pdf in pdf_links:
        if pdf.text.endswith(".pdf") and "inflation" in pdf.text : # Check if the link text is a PDF file
            href = pdf.get("href")
            #print(f"Link Text: {pdf.text} -> URL: {href}")
            new_pdf = {"Year": year_url.rsplit("/",1)[0], "Month": month_url.rsplit("/",1)[0], "PDF Link": url+year_url+month_url+href}
            inflationReportPdfs = pd.concat([inflationReportPdfs, pd.DataFrame([new_pdf])], ignore_index=True)

def get_monthly_links(year_url):
    #print(f"Fetching monthly links from {year_url}...")
    response = requests.get(url+year_url)
    soup = BeautifulSoup(response.text, "html.parser")
    month_links = soup.find_all("a")
    for month in month_links:
        if month.text.rsplit("/",1)[0].isdigit(): # Check if the link text is a month
            href = month.get("href")
            #print(f"Link Text: {month.text} -> URL: {href}")
            get_pdf_links(year_url,href)

year_links = soup.find_all("a")
for year in year_links:
    if year.text.rsplit("/",1)[0].isdigit(): # Check if the link text is a year
        href = year.get("href")
        #print(f"Link Text: {year.text} -> URL: {href}")
        get_monthly_links(href)

print(inflationReportPdfs)