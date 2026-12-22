# 🍃 FoodBridge – Smart Food Waste Redistribution Platform

**Good food deserves another chance.**

FoodBridge is a web-based food redistribution platform that connects food donors with NGOs to reduce food waste and help communities access surplus food.

The platform enables donors to share surplus food, NGOs to discover available donations through an interactive map, and administrators to monitor platform activities.

---

## 📌 Table of Contents

- About the Project
- Problem Statement
- Objectives
- Features
- Application Screenshots
- Technology Stack
- System Architecture
- User Roles
- Database Design
- Project Structure
- Installation and Setup
- Future Enhancements
- Author

---

## 🌍 About the Project

Food waste is a major social and environmental challenge. Restaurants, hostels, and event organizers often have surplus edible food, while many communities need access to food resources.

FoodBridge provides a centralized platform to connect these donors with registered NGOs.

Instead of allowing surplus food to go to waste, donors can list available food, and NGOs can locate and manage donations for collection.

## 🎯 Problem Statement

There is a gap between organizations that have surplus food and NGOs that can distribute it to people in need.

Traditional communication methods make it difficult to identify available food, coordinate pickups, and track donation status.

FoodBridge addresses this problem through a digital platform for food donation management and location-based discovery.

## 🎯 Objectives

- Reduce food wastage by encouraging surplus food donations.
- Connect food donors with NGOs.
- Provide an easy-to-use food donation management system.
- Enable location-based discovery of available food.
- Track donations from submission to completion.
- Provide administrators with an overview of platform activity.

## ✨ Key Features

### 1. Authentication and Role Management
- User registration and login.
- Separate Donor and NGO registration.
- Role-based dashboard access.
- Administrator access.

### 2. Donor Module
- Create food donation listings.
- Enter food name and quantity.
- Specify preparation time.
- Add pickup location.
- Specify safe-consumption deadline.
- View donation history and status.

### 3. NGO Module
- View available food donations.
- Discover donation pickup locations on an interactive map.
- Review food details and safety deadlines.
- Accept or reject donations.
- Track accepted donations through collection and completion.

### 4. Location-Based Donation Discovery
- Interactive maps using Leaflet.js.
- OpenStreetMap integration.
- Select pickup locations using map markers.
- Store latitude and longitude coordinates.
- Display available donation locations to NGOs.

### 5. Admin Module
- Monitor registered users.
- View donation activity.
- Access donation statistics.
- Monitor platform operations.

## 🖥️ Application Preview

Explore the FoodBridge platform through the following screenshots.

### 🏠 Landing Page

The homepage introduces FoodBridge, highlights its mission, and guides users towards donating or finding surplus food.

![FoodBridge Homepage](screenshots/homepage.png)

---

### 🔐 Authentication

| Login Page | Registration Page |
|:---:|:---:|
| ![Login](screenshots/login.png) | ![Registration](screenshots/registration.png) |
| Secure user login | Donor and NGO registration |

---

### 👨‍🍳 Donor Experience

The donor dashboard provides donation statistics and a complete history of food donations.

![Donor Dashboard](screenshots/donor-dashboard.png)

Donors can create new food donation listings with food details, preparation time, pickup location, and safe-consumption deadline.

![Add Food Donation](screenshots/add-donation.png)

---

### 🤝 NGO Experience

NGOs can discover available food donations through an interactive pickup map, review donation details, and manage collection requests.

![NGO Dashboard and Pickup Map](screenshots/ngo-dashboard.png)

---

### 🛡️ Administration

The administrator dashboard provides an overview of platform activity, registered users, and food donation statistics.

![Admin Dashboard](screenshots/admin-dashboard.png)

---

**FoodBridge – Connecting surplus food with communities in need.**
## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| Authentication | Flask-Login |
| Password Security | Werkzeug Password Hashing |
| Interactive Maps | Leaflet.js |
| Map Data | OpenStreetMap |
| Version Control | Git and GitHub |

## 🏗️ System Architecture

The application follows a client-server architecture.

1. Users interact with the frontend through a web browser.
2. Flask handles application routes and business logic.
3. The application communicates with MySQL to store and retrieve data.
4. Leaflet.js displays donation locations using OpenStreetMap.
5. Role-based access determines which dashboard and operations each user can access.

## 👥 User Roles

| Role | Responsibilities |
|---|---|
| Donor | Register, create donations, and track donation status |
| NGO | Discover, accept, reject, and manage donations |
| Admin | Monitor platform activity and statistics |

## 🗄️ Database Design

FoodBridge uses MySQL for persistent data storage.

### Users Table
Stores user information, including:
- User ID
- Full name
- Email
- Phone
- Role
- Organization name
- Address
- Password hash
- Account creation date

### Donations Table
Stores food donation information, including:
- Donation ID
- Donor ID
- NGO ID
- Food name
- Quantity
- Preparation time
- Pickup location
- Pickup latitude and longitude
- Safe-consumption deadline
- Description
- Donation status
- Creation and update timestamps

### Donation Status Workflow

`Pending → Accepted → Collected → Completed`

A donation may also be marked as `Rejected`.

## 📁 Project Structure

```text
FoodBridge/
│
├── database/
│   └── schema.sql
│
├── screenshots/
│   ├── homepage.png
│   ├── login.png
│   ├── registration.png
│   ├── donor-dashboard.png
│   ├── add-donation.png
│   ├── ngo-dashboard.png
│   └── admin-dashboard.png
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── add_donation.html
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3
- MySQL Server
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the repository

```bash
git clone https://github.com/TirthaRaj-dev/FoodBridge.git
cd FoodBridge
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root.

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=foodbridge
SECRET_KEY=your_secret_key
```

Use your own local database credentials. Never publish the actual `.env` file.

### Step 5: Configure MySQL

Create the `foodbridge` database and execute the SQL statements in:

`database/schema.sql`

If the database is already configured, retain your existing data and use the appropriate migration process instead of recreating the tables.

### Step 6: Run the Flask application

```bash
python app.py
```

Open:

http://127.0.0.1:5000/

---

## 🚀 Future Enhancements

- Email and real-time donation notifications.
- Distance-based donation search.
- Improved food safety verification.
- NGO verification system.
- Advanced donation analytics.
- Cloud deployment.
- Mobile-friendly application enhancements.

## 👨‍💻 Author

**Tirtha Raj Biswas**

B.Tech – Computer Science and Engineering

GitHub: https://github.com/TirthaRaj-dev

Project Repository: https://github.com/TirthaRaj-dev/FoodBridge

---

**FoodBridge – Reducing food waste, one donation at a time.**