🚜 FarmRent – Farm Machinery Rental System
📌 Project Overview

FarmRent is a web-based platform built using Flask (Python) that allows farmers to easily rent agricultural machinery and allows machine owners to manage their equipment and bookings efficiently.

The system supports:
----------------------
Farmer registration & login
Machine listing by owners
Online machine booking
Booking approval system
Booking history tracking
Admin/Owner dashboard

⚙️ Tech Stack
Frontend: HTML, CSS, JavaScript
Backend: Python (Flask)
Database: SQLite
Templating Engine: Jinja2

🧑‍🌾 User Roles
--------------
👨‍🌾 Farmer
Register & login
View available machines
Book machines for selected dates
View booking history
👨‍💼 Owner/Admin
Login to dashboard
Add/Edit/Delete machines
View booking requests
Approve/Reject bookings

🚀 Features
------------
🔐 Secure login system (Farmer & Owner)
🚜 Machine listing with images and rent per day
📅 Date-based booking system
⚠️ Conflict checking (prevents double booking)
📊 Booking status tracking (Pending / Approved / Rejected)
🧾 Booking history for farmers
🛠️ Admin control for machines and bookings

Owner adds farming machines
Farmer logs in and views available machines
Farmer selects dates and books a machine
Booking request goes to owner
Owner approves or rejects booking
Farmer sees status in booking history

🛠️ Installation & Setup
------------------------
1. Clone the repository
git clone https://github.com/your-username/farmrent.git
cd farmrent
2. Install dependencies
pip install flask
3. Run the application
python app.py
4. Open in browser
http://127.0.0.1:5000/

🗄️ Database
-------------
Uses SQLite database:

farmrental.db

**Tables include:**
-------------------
farmers
owners
machines
bookings

⚠️ Known Issues / Improvements
-------------------------------
UI can be improved with Bootstrap
Payment system not implemented
Email/SMS notifications not added
Mobile responsiveness can be improved

📌 Future Enhancements
----------------------
Online payment integration 💳
GPS-based machine availability 📍
Rating & review system ⭐
AI-based machine recommendations 🤖

👨‍💻 Author
----------
Nithin Varma
Project: Farm Machinery Rental System
Built with ❤️ using Flask

📜 License
-----------
This project is for educational purposes only.
