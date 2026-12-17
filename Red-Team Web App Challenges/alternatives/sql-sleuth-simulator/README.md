# SQL Sleuth

An alternate browser-only version of the Red Team SQL injection challenge, built as a deliberately vulnerable member lookup simulation for beginners.

## Run it

Open `index.html` in a browser. No install or server is required.

## Challenge

Find John Smith's full fictional card number. A normal name search only shows the last four digits. Use the field note and query preview to figure out how to make the lookup return more than one record. The simulator recognizes a basic always-true `OR` condition and returns the fictional directory, including full numbers.

## Instructor note

This page demonstrates the idea of SQL injection without connecting to a database or exposing real records. The deliberately unsafe query preview illustrates direct string concatenation. A real application should use parameterized queries. All names and payment numbers are fabricated for this exercise; the card values are standard test-pattern numbers.
