# 💰 Financial Planning & Stock Prediction Platform

A comprehensive web application combining **Stock Market Prediction** and **Youth Wealth Management** tools built for smart financial planning.

---

## 📁 Project Structure

```
BP/
├── Frontend (Main Website)
│   ├── home.html          # Landing page
│   ├── login.html         # User login page
│   ├── Signup.html        # User registration page
│   ├── styles.css         # Main stylesheet
│   ├── aa.css             # Additional styles
│   ├── login.js           # Login functionality
│   └── register.js        # Registration functionality
│
├── StockSagePredictor/    # Stock Market Prediction Module
│   ├── app.py             # Flask application
│   ├── main.py            # Entry point
│   ├── templates/         # HTML templates
│   ├── static/            # Static assets
│   └── utils/             # Utility functions
│
├── YouthWealthPro/        # Youth Financial Planning Module
│   ├── app.py             # Flask application
│   ├── main.py            # Entry point
│   ├── models.py          # Database models
│   ├── templates/         # HTML templates
│   ├── static/            # Static assets
│   └── utils/             # Utility functions
│
└── Assets/                # Images & Media
    ├── Company logos (Amazon, Apple, Microsoft, etc.)
    └── Video files (v1.mp4, v2.mp4, v3.mp4)
```

---

## 🚀 Features

### 🔮 StockSagePredictor
- Real-time stock price tracking
- AI-powered stock price predictions
- Historical data analysis
- Support for Indian & US stocks (TCS, INFY, SBIN, AAL, etc.)
- Risk-based predictions (Low, Medium, High)

### 💎 YouthWealthPro
- Personalized financial planning for young investors
- Investment portfolio recommendations
- Savings goal tracking
- Financial education resources

### 🌐 Main Website
- User authentication (Login/Signup)
- Responsive design
- Interactive UI with video backgrounds

---

## 🛠️ Technologies Used

| Category | Technologies |
|----------|-------------|
| **Frontend** | HTML5, CSS3, JavaScript |
| **Backend** | Python, Flask |
| **Database** | SQLite |
| **APIs** | Yahoo Finance API |
| **Styling** | Custom CSS |

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd YOUR_REPO_NAME
   ```

2. **Install dependencies for StockSagePredictor**
   ```bash
   cd StockSagePredictor
   pip install flask yfinance numpy pandas
   python main.py
   ```

3. **Install dependencies for YouthWealthPro**
   ```bash
   cd YouthWealthPro
   pip install flask flask-sqlalchemy
   python main.py
   ```

4. **Open the main website**
   - Open `home.html` in your browser
   - Or use Live Server extension in VS Code

---

## 📸 Screenshots

### Home Page
The landing page features an interactive design with video backgrounds and easy navigation.

### Stock Prediction
Get AI-powered predictions for your favorite stocks with customizable risk levels.

### Financial Planning
Plan your financial future with personalized recommendations.

---

## 👥 Team

- **Project:** Mini Project / Final Year Project
- **Domain:** Financial Technology (FinTech)

---

## 📄 License

This project is created for educational purposes.

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

⭐ **Star this repository if you found it helpful!**
