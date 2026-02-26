🍽️ FoodConnect

FoodConnect is a web-based platform designed to connect food donors, receivers, and volunteers to reduce food waste and support communities in need.

The system enables seamless food donation management, real-time communication, and role-based dashboards for efficient coordination.

🚀 Features

👤 User Authentication (Donor, Receiver, Volunteer, Admin)

📦 Create and Manage Food Donations

🔍 Search Available Donations

💬 Messaging / Communication System

📊 Admin Dashboard & Analytics

🔔 Notification System

🎨 Clean and Responsive UI

🏗️ Tech Stack

Backend

Python

Flask

SQLAlchemy

Frontend

HTML

CSS

JavaScript

Database

SQLite (default)

Other Tools

Environment-based configuration

Role-based access control

📂 Project Structure
FoodConnect/
│
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── static/
├── templates/
└── .gitignore
⚙️ Installation & Setup
1️⃣ Clone the Repository
git clone https://github.com/Buddhi7777/FoodConnect.git
cd FoodConnect
2️⃣ Create Virtual Environment
python -m venv venv
venv\Scripts\activate   # Windows
3️⃣ Install Dependencies
pip install -r requirements.txt
4️⃣ Run the Application
python app.py

The application will start locally on:

http://127.0.0.1:5000
👥 User Roles
🟢 Donor

Add food donations

Edit or delete donations

Track donation status

🔵 Receiver

Search available food

Request donations

View request status

🟠 Volunteer

View assigned deliveries

Update delivery status

🔴 Admin

Manage users

Monitor donations

View analytics dashboard

🔐 Environment Configuration

Ensure required environment variables are configured if using production settings.

Example:

SECRET_KEY=your_secret_key
DATABASE_URL=your_database_url
📈 Future Improvements

Payment integration for donation logistics

Real-time chat system upgrade

Map-based donation tracking

Cloud deployment support

Email & SMS notifications

🤝 Contributing

Contributions are welcome.

Fork the repository

Create a new branch

Make changes

Submit a Pull Request

📜 License

This project is open-source and available under the MIT License.
