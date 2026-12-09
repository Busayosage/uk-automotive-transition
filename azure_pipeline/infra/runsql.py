"""Run a .sql file (GO-separated) or a query against Azure SQL using the signed-in Azure CLI identity.

Usage: SRV=<server> DB=<database> python3 runsql.py file.sql
       SRV=<server> DB=<database> python3 runsql.py -q "SELECT 1"
Uses `az account get-access-token`; no passwords or connection strings are stored.
"""
import os
import re
import struct
import subprocess
import sys

import pyodbc

tok = subprocess.check_output(["az", "account", "get-access-token", "--resource", "https://database.windows.net/",
                               "--query", "accessToken", "-o", "tsv"]).decode().strip().encode("utf-16-le")
conn = pyodbc.connect(
    "Driver={ODBC Driver 18 for SQL Server};Server=tcp:%s.database.windows.net,1433;Database=%s;Encrypt=yes;Connection Timeout=90"
    % (os.environ["SRV"], os.environ["DB"]),
    attrs_before={1256: struct.pack("<I%ds" % len(tok), len(tok), tok)}, autocommit=True)
cur = conn.cursor()
sql = open(sys.argv[1]).read() if sys.argv[1] != "-q" else sys.argv[2]
for batch in re.split(r"^\s*GO\s*$", sql, flags=re.M | re.I):
    if batch.strip():
        cur.execute(batch)
        while True:
            if cur.description:
                print("|".join(d[0] for d in cur.description))
                for r in cur.fetchall():
                    print("|".join(str(x) for x in r))
            if not cur.nextset():
                break
print("OK")
