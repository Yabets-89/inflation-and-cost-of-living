#!/usr/bin/env python
import pandas as pd
import requests
import json
import psycopg2
import psycopg2.extras as extras
import os

# ## Load
# Load data into Postgres database

def getConnection():
    conn = psycopg2.connect(
        host="postgres", # changed from 'localhost' so it would work with docker
        database=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"], #your postgres username
        password=os.environ["POSTGRES_PASSWORD"])
    return conn

