"""
This script is responsible for extracting, transforming, and loading (ETL) data for the
ESS (Ethiopian Statistical Service) system. It connects to the source database, retrieves
the necessary data, applies transformations as required, and loads the processed data into
the target database or data warehouse.

The extraction process is based on the Year and Month parameters, which are used to filter
the data for the specified time period. Therefore the first task will be checking if the data
for the current Year and Month already exists in the target database.

Using the Year and Month parameters, the script will look up the Google Drive folder to retrieve
the PDF files for the specified time period. The script will then extract the relevant data from
the PDF files, transform it into a structured format, and load it into the target database.
"""

import os
import requests
import pandas as pd
from datetime import datetime
import ess_pdfplumber as pdfplumber
from sqlalchemy import create_engine
from bs4 import BeautifulSoup
import dbconnect as db
import psycopg2
import psycopg2.extras as extras
import load_db as load

# ---------------------------------------------------------------
# CONFIGURATION: Replace with your actual Google Drive folder ID
# To get the folder ID: open the folder in Google Drive, copy the
# ID from the URL: drive.google.com/drive/folders/<FOLDER_ID>
# Make sure the folder is shared as "Anyone with the link"
# ---------------------------------------------------------------
GDRIVE_FOLDER_ID = "YOUR_GOOGLE_DRIVE_FOLDER_ID_HERE"

# Google Drive API endpoint for listing files in a public folder
GDRIVE_API_URL = "https://www.googleapis.com/drive/v3/files"

# Google Drive API key (only needed if folder is public but API requires it)
# You can get a free key from https://console.cloud.google.com/
# For public folders, a simple API key (no OAuth) is sufficient
GDRIVE_API_KEY = "YOUR_GOOGLE_API_KEY_HERE"


def get_last_month_year():
    """
    Returns the next month and year to process as a tuple (month, year),
    based on the latest data already loaded in the target database.
    Falls back to one month before the current date if the DB is empty or errors.
    """
    def fallback_to_current():
        """Returns (month, year) for the most recent month based on today's date."""
        now = datetime.now()
        last_month = now.month - 1 if now.month > 1 else 12
        last_year = now.year if now.month > 1 else now.year - 1
        return last_month, last_year

    conn = db.getConnection()
    cursor = conn.cursor()
    result = None

    try:
        cursor.execute(
            "SELECT year, MAX(month) FROM table1 "
            "WHERE year IN (SELECT MAX(year) FROM table1) GROUP BY year;"
        )
        result = cursor.fetchall()
    except (Exception, psycopg2.DatabaseError) as error:
        print("DB Error: %s" % error)
        conn.rollback()
        return fallback_to_current()  # Early return on DB error; finally still closes cursor
    finally:
        cursor.close()  # Always runs — safe because no double-close in except anymore

    if not result:
        # DB is empty: fallback to last month based on current date
        last_month, last_year = fallback_to_current()
    else:
        # Unpack the single result row: query returns (year, MAX(month))
        last_year, last_month = result[0][0], result[0][1]

    # Advance to the next month (the one we need to fetch)
    if last_month == 12:
        last_month = 1
        last_year += 1
    else:
        last_month += 1

    return last_month, last_year


def get_pdf_link():
    """
    Searches the public Google Drive folder for an inflation PDF
    matching the target year and month.

    The script expects files in the folder to be named in a way that
    includes the year, month, and the word 'inflation'.
    e.g. "inflation_2025_03.pdf"

    Returns:
        tuple: (year, month, direct_download_url) or (year, month, None)
    """
    print("Looking for PDF link on Google Drive...")
    month, year = get_last_month_year()
    mm = f"{month:02d}"  # Zero-padded month, e.g. "03"

    print(f"Searching for inflation PDF for {year}/{mm} in Google Drive folder...")

    # Query the Google Drive folder for files containing 'inflation' in their name
    params = {
        "q": (
            f"'{GDRIVE_FOLDER_ID}' in parents "
            f"and name contains 'inflation' "
            f"and mimeType='application/pdf'"
        ),
        "fields": "files(id, name)",
        "key": GDRIVE_API_KEY,
    }

    try:
        response = requests.get(GDRIVE_API_URL, params=params)
        response.raise_for_status()
        files = response.json().get("files", [])
    except requests.exceptions.RequestException as e:
        print(f"Error accessing Google Drive: {e}")
        return year, month, None

    # Search through results for a file matching the target year and month
    for file in files:
        name = file["name"].lower()
        file_id = file["id"]
        print(f"Found file: {file['name']}")

        # Match files that contain both the year and zero-padded month in their name
        if str(year) in name and mm in name:
            # Build the direct download URL for the matched file
            download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
            print(f"Matched PDF: {file['name']} → {download_url}")
            return year, month, download_url

    print(f"No matching PDF found for Year: {year}, Month: {mm}")
    return year, month, None


def main():
    year, month, pdf_link = get_pdf_link()
    if pdf_link is None:
        print("No PDF link found. Exiting.")
        return 0

    print(f"PDF Link: {pdf_link}")

    # Extract data from the PDF
    dts = pdfplumber.extract_all_text_from_url(year, month, pdf_link)

    conn = db.getConnection()

    print("Creating tables if not exist...")
    load.create_table1(conn)
    load.create_table2(conn)
    load.create_table3(conn)
    load.create_table4(conn)
    load.create_table5(conn)

    print("Loading...1/5")
    load.insert_values(conn, dts[0], 'table1', "year, month, month_year")
    print("Loading...2/5")
    load.insert_values(conn, dts[1], 'table2', "year, month, cpi_items")
    print("Loading...3/5")
    load.insert_values(conn, dts[2], 'table3', "year, month, data_month")
    print("Loading...4/5")
    load.insert_values(conn, dts[3], 'table4', "year, month, data_month")
    print("Loading...5/5")
    load.insert_values(conn, dts[4], 'table5', "year, month, data_month")
    print("Finished.")


if __name__ == "__main__":
    main()