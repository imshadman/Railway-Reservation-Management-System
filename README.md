<<<<<<< HEAD
# SmartRail AI System

A modern, intelligent Railway Reservation Management System built with Python (Flask) and MySQL. This system features dynamic pricing, AI waitlist prediction, smart seat allocation, and anti-bot validation.

## Features Developed
- **Modern User Interface**: Tailwind CSS + Custom micro-animations. Glassmorphic dashboards.
- **Dynamic Pricing Engine**: Automatically handles surge pricing based on total seat occupancy (15% markup if > 50% booked).
- **AI-WL Prediction Simulator**: Waitlisted tickets get a predicted confirmation percentage.
- **Smart Seat Allocation**: Automatically groups passengers in the same PNR together and prioritizes Lower Berths for Seniors (60+).
- **Anti-Bot Tatkal validation**: Prevents instant form submissions (< 5 seconds).

## Setup Instructions

### 1. Database Setup (MySQL Workbench)
1. Open MySQL Workbench and log in as `root` (or your user).
2. Open the file `database.sql` provided in this directory.
3. Run the entire SQL script. It will create the `Reservation_Management_System` database and populate it with sample users, trains, routes, and coaches.

### 2. Python Environment Setup
1. Open a terminal in this project folder (`c:\Study\Project\DBMS`).
2. (Optional) Create a virtual environment: `python -m venv venv` and activate it.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Running the App
1. Start the Flask server:
   ```bash
   python app.py
   ```
2. Open your browser and navigate to `http://127.0.0.1:5000/`.

### 4. Testing Guide
- **Login Credentials**: Use `rahul@example.com` / `rahul@123` (this is pre-filled on the login screen).
- **Test Booking**: Search from `bct` to `ndls`. 
- **Dynamic Pricing**: If you book enough tickets to cross 50% of the train's capacity, the price will automatically increase.
- **Smart Allocation**: When booking, make sure to add one passenger with Age > 60. The backend logs will prioritize them for a Lower Berth.
- **Admin Panel**: Visit `http://127.0.0.1:5000/admin` to see the live metrics dashboard.
=======
# Railway-Reservation-Management-System
>>>>>>> d55f23e8904ae2b5a0e16b270122974c78cfd29d
