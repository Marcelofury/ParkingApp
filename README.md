# README.md

# Smart Parking Management System

A comprehensive desktop application for managing parking facilities with advanced features including payment processing, receipt generation, email notifications, and detailed reporting.

## 🚀 Features

### Core Functionality
- **User Authentication**: Secure login/registration with role-based access
- **Parking Management**: Real-time slot allocation and vehicle tracking
- **Payment Processing**: Automated fee calculation with multiple payment methods
- **Receipt Generation**: PDF receipts with email delivery
- **Admin Dashboard**: Complete system management interface

### Advanced Features
- **Search & Filter**: Advanced search across all records
- **Report Generation**: PDF and Excel reports with customizable date ranges
- **Email Integration**: Automated receipt delivery
- **Configurable Settings**: Flexible rate configuration and system settings
- **Real-time Dashboard**: Live statistics and monitoring
- **Data Validation**: Comprehensive input validation and error handling
- **Logging System**: Detailed application logging with rotation

## 🏗️ Architecture

### Project Structure
```
ParkingApp/
├── main.py              # Application entry point
├── auth.py              # Authentication & main controller
├── dashboard.py         # User dashboard with search/filter
├── admin_dashboard.py   # Admin management interface
├── payments.py          # Payment processing & receipts
├── db.py               # Database operations
├── config.py           # Configuration management
├── logger.py           # Logging system
├── validators.py       # Input validation
├── email_sender.py     # Email functionality
├── report_generator.py # PDF/Excel report generation
├── models/             # Data models (MVC pattern)
│   ├── users.py
│   ├── vehicles.py
│   └── slots.py
├── utils/              # Utility modules
│   ├── theme.py        # UI themes and constants
│   └── toast.py        # Toast notifications
├── assets/             # UI assets and images
├── logs/               # Application logs (auto-created)
├── reports/            # Generated reports (auto-created)
├── requirements.txt    # Python dependencies
├── config.json         # Configuration file (auto-created)
└── parking.db          # SQLite database (auto-created)
```

### Technology Stack
- **Framework**: Tkinter (Python standard library)
- **Database**: SQLite with comprehensive schema
- **Reports**: ReportLab (PDF), Pandas (Excel)
- **Email**: SMTP with TLS support
- **Security**: Password hashing, input validation
- **Logging**: Rotating file handlers

## 📋 Requirements

### System Requirements
- Python 3.8 or higher
- Windows, macOS, or Linux
- 100MB disk space
- 512MB RAM minimum

### Dependencies

#### Core (Required - uses Python standard library only)
- tkinter
- sqlite3
- hashlib
- logging
- smtplib
- datetime
- json

#### Optional (for enhanced features)
```bash
pip install reportlab pandas openpyxl psutil
```

## 🚀 Installation

### Quick Start (Basic Features)
1. Clone or download the project
2. Navigate to the project directory
3. Run the application:
   ```bash
   python main.py
   ```

### Full Installation (All Features)
1. Install Python dependencies:
   ```bash
   pip install reportlab pandas openpyxl psutil
   ```
2. Run the application:
   ```bash
   python main.py
   ```

### First Run Setup
On first launch, the application will automatically:
- Create the SQLite database with tables
- Generate a default configuration file
- Create necessary directories (logs, reports)
- Set up the default admin account:
  - **Username**: admin
  - **Password**: admin123

## 🎯 Usage Guide

### For Users

#### Login & Registration
- Register new accounts with validation
- Secure login with password hashing
- Role-based dashboard redirection

#### Parking Operations
- **Quick Park**: Enter vehicle details for instant parking
- **Exit Vehicle**: Process exit with automatic fee calculation
- **Search Records**: Find vehicles by number, type, or user
- **Real-time Updates**: Live dashboard with current statistics

#### Payments & Receipts
- Automatic fee calculation based on duration
- Multiple payment methods (cash, card, digital)
- PDF receipt generation
- Email receipt delivery
- Payment history and search

### For Administrators

#### User Management
- Add/edit/delete user accounts
- Password reset functionality
- Role assignment (user/admin)
- User activity monitoring

#### Slot Management
- Create/edit/delete parking slots
- Configurable vehicle type restrictions
- Individual slot rate settings
- Slot utilization tracking

#### System Configuration
- Parking rate management
- Email server configuration
- System settings and preferences
- Database maintenance

#### Reports & Analytics
- **PDF Reports**: Parking summaries, daily/monthly reports
- **Excel Exports**: Payment data, user reports, slot utilization
- **Real-time Statistics**: Revenue tracking, usage patterns
- **System Monitoring**: Performance metrics, error tracking

## ⚙️ Configuration

### Config File (config.json)
The application uses a comprehensive configuration system:

```json
{
  "database": {
    "filename": "parking.db"
  },
  "parking_fees": {
    "car_hourly_rate": 5.0,
    "motorcycle_hourly_rate": 3.0,
    "minimum_charge_hours": 1,
    "grace_period_minutes": 15
  },
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "use_tls": true
  },
  "ui": {
    "window_width": 1000,
    "window_height": 700,
    "theme": "light",
    "auto_refresh_seconds": 30
  }
}
```

### Email Setup
For email functionality:
1. Configure SMTP settings in the admin dashboard
2. For Gmail: Use app-specific passwords
3. Test connection using the built-in test feature

## 🔐 Security Features

### Authentication
- Password hashing using SHA-256
- Session management with role validation
- Input sanitization and validation
- SQL injection prevention

### Data Protection
- Comprehensive input validation
- Error handling with logging
- Secure database operations
- Configuration file protection

## 📊 Database Schema

### Tables Overview
- **users**: User accounts with roles and authentication
- **slots**: Parking slots with type restrictions and rates
- **vehicles**: Parking records with entry/exit tracking
- **payments**: Payment transactions with receipt tracking
- **system_settings**: Configurable application settings

### Key Features
- Foreign key relationships
- Automatic timestamps
- Soft deletes for users
- Transaction support

## 🔧 Keyboard Shortcuts

- `Ctrl+L`: Go to Login page
- `Ctrl+R` / `F5`: Refresh current page
- `Ctrl+Q`: Quit application
- `Escape`: Clear current form/Cancel operation
- `Enter`: Submit current form

## 📝 Logging

### Log Levels
- **INFO**: Normal operations, user actions
- **WARNING**: Non-critical issues, failed login attempts
- **ERROR**: Serious errors, database issues
- **DEBUG**: Detailed debugging information

### Log Files
- Location: `logs/parking_app.log`
- Automatic rotation when files exceed 10MB
- Keeps 3 backup files
- Configurable log levels and file sizes

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check file permissions
   - Ensure SQLite support
   - Verify disk space

2. **Email Not Working**
   - Verify SMTP configuration
   - Check network connectivity
   - Use app-specific passwords for Gmail

3. **Reports Not Generating**
   - Install optional dependencies: `pip install reportlab pandas openpyxl`
   - Check file permissions in reports directory

4. **UI Issues**
   - Verify Python version (3.8+)
   - Check tkinter installation
   - Update display drivers

### Debug Mode
Enable debug logging by modifying `config.json`:
```json
{
  "logging": {
    "level": "DEBUG"
  }
}
```

## 🚀 Development

### Code Style
- PEP 8 compliance
- Type hints where applicable
- Comprehensive docstrings
- Modular architecture

### Testing
Run basic functionality tests:
```bash
python -m unittest discover tests/
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Follow code style guidelines
4. Add tests for new features
5. Submit pull request

## 📈 Performance

### Optimization Features
- Database indexing on frequently queried columns
- Lazy loading of large datasets
- Efficient memory management
- Optimized UI refresh cycles

### Scalability
- Supports thousands of parking records
- Efficient search algorithms
- Paginated data display
- Background processing for reports

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Support

### Getting Help
1. Check the troubleshooting section
2. Review application logs
3. Check configuration settings
4. Verify system requirements

### Feature Requests
Submit feature requests with:
- Clear description
- Use case scenarios
- Expected behavior
- Screenshots if applicable

## 🔄 Updates and Maintenance

### Regular Maintenance
- Monitor log files for errors
- Backup database regularly
- Update configuration as needed
- Clear old report files

### Version Updates
- Review changelog before updating
- Backup current installation
- Test in development environment
- Monitor application after update

---

## 📞 Contact

For technical support or questions about the Smart Parking Management System, please refer to the documentation or create an issue in the project repository.

**Happy Parking! 🚗**