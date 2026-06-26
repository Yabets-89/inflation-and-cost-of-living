#!/usr/bin/env python
import pandas as pd
import requests
import json
import psycopg2
import psycopg2.extras as extras
import os
import dbconnect as db
import ess_pdfplumber as pdf

# ## Load
# Load data into Postgres database
import os
def create_table1(conn):
    cur = conn.cursor() 
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS public.table1(
        record_id BIGSERIAL PRIMARY KEY,
        year integer,
        month integer,
        month_year VARCHAR(100),
        general float,
        food float,
        non_food float,
        updated timestamp default NOW(),
        UNIQUE(year, month, month_year));
        """)
    except (Exception, psycopg2.DatabaseError) as error: 
        print(error) 
        conn.rollback()
    else:
        conn.commit()

def create_table2(conn):
    cur = conn.cursor() 
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS public.table2(
        record_id BIGSERIAL PRIMARY KEY,
        year integer,
        month integer,
        cpi_items VARCHAR(100),
        weight float,
        year_on_year float,
        month_to_month float,
        updated timestamp default NOW(),
        UNIQUE(year, month, cpi_items));
        """)
    except (Exception, psycopg2.DatabaseError) as error: 
        print(error) 
        conn.rollback()
    else:
        conn.commit()

def create_table3(conn):
    cur = conn.cursor() 
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS public.table3(
        record_id BIGSERIAL PRIMARY KEY,
        year integer,
        month integer,
        data_month VARCHAR(100),
        month_to_month float,
        updated timestamp default NOW(),
        UNIQUE(year, month, data_month));
        """)
    except (Exception, psycopg2.DatabaseError) as error: 
        print(error) 
        conn.rollback()
    else:
        conn.commit()


def create_table4(conn):
    cur = conn.cursor() 
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS public.table4(
        record_id BIGSERIAL PRIMARY KEY,
        year integer,
        month integer,
        data_month VARCHAR(100),
        moving_average_overall_cpi float,
        moving_average_overall_inflation float,
        updated timestamp default NOW(),
        UNIQUE(year, month, data_month));
        """)
    except (Exception, psycopg2.DatabaseError) as error: 
        print(error) 
        conn.rollback()
    else:
        conn.commit()


def create_table5(conn):
    cur = conn.cursor() 
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS public.table5(
        record_id BIGSERIAL PRIMARY KEY,
        year integer,
        month integer,
        data_month VARCHAR(100),
        moving_average_food_inflation float,
        moving_average_non_food_inflation float,
        updated timestamp default NOW(),
        UNIQUE(year, month, data_month));
        """)
    except (Exception, psycopg2.DatabaseError) as error: 
        print(error) 
        conn.rollback()
    else:
        conn.commit()


def insert_values(conn, df, table, unique_cols):
    tuples = [tuple(x) for x in df.to_numpy()]
    cols = ','.join(list(df.columns)) 
    query = """INSERT INTO %s(%s) VALUES %%s ON CONFLICT (%s) DO UPDATE SET updated = NOW();""" % (table, cols,unique_cols) 
    print(query)
    cursor = conn.cursor() 
    try: 
        extras.execute_values(cursor, query, tuples) 
        conn.commit() 
    except (Exception, psycopg2.DatabaseError) as error: 
        print("Error: %s" % error) 
        conn.rollback() 
        cursor.close() 
        return 1
    cursor.close()
"""
def main():
       
    api_key = "d12e1ce9-5ce2-48e8-9811-3a76e6c68af5" 
    
    conn = db.getConnection()
    

    print("Transforming...")
    create_table1(conn)
    create_table2(conn)
    create_table3(conn)
    create_table4(conn)
    create_table5(conn)

    
    print("Loading...1/5")
    insert_values(conn, pdf.getDataset(0), 'table1', "year, month, month_year")
    print("Loading...2/5")
    insert_values(conn, pdf.getDataset(1), 'table2', "year, month, cpi_items")
    print("Loading...3/5")
    insert_values(conn, pdf.getDataset(2), 'table3', "year, month, data_month")
    print("Loading...4/5")
    insert_values(conn, pdf.getDataset(3), 'table4', "year, month, data_month")
    print("Loading...5/5")
    insert_values(conn, pdf.getDataset(4), 'table5',"year, month, data_month")
    print("Finished.")

if __name__ == "__main__":
    main()

"""