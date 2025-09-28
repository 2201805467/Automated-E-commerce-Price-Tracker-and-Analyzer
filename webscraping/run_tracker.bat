@echo off
REM --- SET PROJECT DIRECTORY ---
cd "C:\Users\taha\OneDrive\Desktop\webscraping"

REM --- RUN PYTHON WITH NEW FILE NAME ---
REM We are using the correct file name here, including the space, enclosed in quotes.
"C:/Program Files/Python313/python.exe" "C:\Users\taha\OneDrive\Desktop\webscraping\E-commerce Price Tracker.py" > run_log.txt 2>&1

