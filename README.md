# WhatsApp Automation Experiment

A personal Python project exploring browser-based WhatsApp automation using Selenium, PyAutoGUI, and spreadsheet-based contact management.

## Overview

This project started as an experiment to understand how repetitive WhatsApp messaging tasks could be automated. It initially focused on sending text messages and was later extended to explore sending file attachments through WhatsApp Web.

The project helped me learn about browser automation, UI interaction, handling dynamic web elements, and managing data using spreadsheets.

## Technologies Used

- **Python** – Core programming language
- **Selenium** – Browser automation and interaction with WhatsApp Web
- **PyAutoGUI** – Keyboard and mouse automation
- **ezodf** – Reading and updating OpenDocument spreadsheets
- **Firefox WebDriver** – Browser automation environment

## How It Works

1. Reads contact information and processing status from an OpenDocument spreadsheet.
2. Opens WhatsApp Web through a Selenium-controlled Firefox session.
3. Navigates to the relevant chat using the contact's phone number.
4. Attempts to interact with the chat interface and upload the configured attachment.
5. Updates the spreadsheet with a processing status.

The project also includes basic handling for invalid numbers, interface delays, and retry attempts.

## Current Status

This is an experimental learning project, not a production-ready messaging application.

- Basic browser-based automation was explored.
- Spreadsheet-based contact management was implemented.
- Attachment-upload functionality was experimented with.
- Reliable delivery verification and further improvements remain incomplete.

## What I Learned

- Automating browser interactions using Selenium.
- Working with dynamic web elements and explicit waits.
- Handling UI interactions and timing issues.
- Reading and updating spreadsheet data programmatically.
- Understanding the limitations of automating third-party web interfaces.

## Future Improvements

- Improve error handling and execution reliability.
- Separate configuration from application logic.
- Improve logging and reporting.
- Add more reliable validation of message and attachment processing.
- Explore safer and more maintainable automation approaches.

## Note

This project was developed for personal learning and experimentation. Use it only with your own account and consenting test recipients. Avoid unsolicited or bulk messaging and follow WhatsApp's applicable terms and policies.

The automation depends on WhatsApp Web's interface, which may change and cause the project to stop working.
