# 🎉 Happenings – Event Booking & Management Platform

Happenings is a full-stack web application built using Django that enables users to discover, explore, and book tickets for social events such as concerts, festivals, and parties. The platform provides a seamless experience for event-goers while offering powerful management tools for organizers and administrators.

---

## 🚀 Overview

Happenings is designed as a **multi-role platform** with three main user types:

* 👤 Event-Goers (Guests & Registered Users)
* 🧑‍💼 Event Organizers
* 🛠️ Admin

The system simplifies event discovery and ticket booking while enabling organizers to manage events efficiently and admins to monitor platform activities.

---

## ✨ Key Features

### 👤 User Features

* Browse events by date, venue, and category
* Search and filter events
* Like events ❤️ and view trending events
* Book tickets (VIP & Standard)
* Early bird pricing system ⏳
* Download e-tickets (PDF with QR code)
* View booking history
* Cancel bookings with refund handling
* Submit ratings and reviews ⭐
* Raise complaints
* View event highlights (images/videos)

---

### 🧑‍💼 Organizer Features

* Create and manage events
* Set ticket pricing and capacity
* Configure early bird offers
* View bookings and attendee details
* Approve/reject booking requests
* Track revenue with monthly analytics 📊
* Manage event attendees (check-in system)
* Send broadcast emails to attendees 📧
* Manage artists linked to events
* Upload event highlights (media gallery)
* Export attendee reports as PDF

---

### 🛠️ Admin Features

* Admin dashboard with analytics
* Approve/reject organizers
* Verify and manage event listings
* Monitor bookings and platform activity
* Manage users and organizers
* Handle complaints
* Create and manage announcements
* Track revenue and growth trends

---

## 🛠️ Tech Stack

* **Backend:** Python, Django
* **Frontend:** HTML, CSS, Bootstrap
* **Database:** SQLite / MySQL
* **Libraries Used:**

  * ReportLab (PDF ticket & reports)
  * Django ORM
  * SMTP (Email notifications)

---

## 📊 Advanced Functionalities

* 🔥 Trending events based on likes
* 📈 Revenue analytics (monthly/yearly)
* 🎟️ Dynamic ticket pricing (Early Bird logic)
* 📄 PDF ticket generation with QR code
* 📧 Bulk email broadcasting system
* 📋 Attendee tracking & reporting
* 🎬 Event highlights (image/video uploads)

---

## 📁 Project Structure

```
happenings/
│
├── happenings_app/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── templates/
│   ├── static/
│
├── project/
│   ├── settings.py
│   ├── urls.py
│
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
```

---

## ⚙️ Installation & Setup

```bash
git clone https://github.com/your-username/happenings.git
cd happenings

# Create virtual environment
python -m venv venv
venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

---

## 🔐 User Roles Summary

| Role      | Access                         |
| --------- | ------------------------------ |
| Guest     | Browse events                  |
| User      | Book tickets, review, complain |
| Organizer | Manage events & attendees      |
| Admin     | Full system control            |

---

## 📌 Future Enhancements

* Online payment gateway integration (Razorpay/Stripe)
* Real-time notifications
* Mobile responsive UI improvements
* Event recommendation system (AI/ML)
* Social sharing features

---

## 👨‍💻 Author

**Abhay K S**
Full Stack Developer (Python Django)

---

## ⭐ Conclusion

Happenings provides a complete ecosystem for event discovery, booking, and management. It combines user-friendly design with powerful backend features, making it a scalable solution for modern event platforms.
