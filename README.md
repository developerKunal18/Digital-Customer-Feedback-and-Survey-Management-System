# Digital Customer Feedback and Survey Management System

## Overview

A Python-based command-line application that allows businesses
to register customers, create surveys, collect feedback,
and analyze customer satisfaction.

## Technologies Used

- Python
- JSON
- CSV
- Object-Oriented Programming
- File Handling
- Datetime Module

## Features

1. Customer registration
2. Survey creation
3. Rating questions
4. Text-based questions
5. Survey activation and deactivation
6. Feedback submission
7. Duplicate submission prevention
8. Survey response viewing
9. Customer feedback history
10. Survey rating analysis
11. CSV report generation

## Installation

Clone the repository:

    git clone YOUR_REPOSITORY_URL

Open the project directory:

    cd Customer_Feedback_System

Create a virtual environment:

    python -m venv venv

Activate on Windows:

    venv\Scripts\activate

Install requirements:

    pip install -r requirements.txt

## Run

    python main.py

## Example Workflow

1. Register a customer.
2. Create a survey named Customer Service Review.
3. Add a rating question:
   How would you rate our customer service?
4. Add a text question:
   What improvements would you suggest?
5. Submit feedback using the registered customer ID.
6. View submitted survey responses.
7. Generate the survey report.
8. Export the responses to CSV.

## Rating System

| Rating | Meaning |
|---|---|
| 1 | Very Poor |
| 2 | Poor |
| 3 | Average |
| 4 | Good |
| 5 | Excellent |

## Data Storage

The application stores customers, surveys, and responses
in separate JSON files inside the data directory.

## Future Improvements

- Django web interface
- MySQL database integration
- Graphical feedback dashboard
- Anonymous feedback option
- Survey expiry dates
- PDF report generation
- Email survey invitations
- Customer satisfaction charts
