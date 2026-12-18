
# SmartSpend

### Intelligent Personal Finance Management and Spending Prediction System

SmartSpend is a web-based personal finance management
application that helps users track expenses, manage monthly
budgets, predict future spending and make informed
financial decisions.

Developed as an IT Engineering capstone project.

## Developer

- Name: Ankhi Nilima Akter
- University: Kyungsung University
- Department: IT Engineering
- Project Year: 2026

## Project Objectives

- Improve personal financial awareness.
- Help users manage monthly spending limits.
- Predict future monthly expenses.
- Reduce the risk of budget overspending.
- Compare statistical and machine learning predictions.
- Provide personalized financial recommendations.

## Key Features

### Financial Management

- Monthly budget management
- Expense tracking
- Add, edit and delete transactions
- Monthly spending filters
- Remaining balance calculation
- Budget usage monitoring

### Spending Analytics

- Category-based spending analysis
- Monthly spending trends
- Interactive doughnut charts
- Monthly spending bar charts
- Highest spending category identification

### Statistical Spending Prediction

- Average daily spending calculation
- Future spending estimation
- Predicted monthly expenses
- Recommended daily spending limits

### Machine Learning

- Linear Regression prediction model
- Historical financial data preprocessing
- Feature engineering
- Statistical and ML model comparison
- MAE, RMSE and R-squared evaluation

### What-If Purchase Simulator

Users can simulate a planned purchase and understand
its potential impact on their monthly budget before
recording an actual expense.

### Smart Recommendations

- Personalized spending suggestions
- Category-based spending recommendations
- Daily spending limit recommendations
- Budget management guidance

### Predictive Budget Alerts

- Actual overspending alerts
- Predicted overspending alerts
- Budget usage warnings
- Safe spending notifications

### Simulated Bank Integration

- CSV transaction import
- Automatic transaction categorization
- Duplicate transaction detection
- Transaction validation
- Manual and imported transaction labels

### User Authentication and Security

- User registration
- Secure login and logout
- Password hashing
- Personal financial data isolation
- CSRF protection
- Session management
- Security response headers

### Modern User Interface

- Modern FinTech dashboard
- Sidebar navigation
- Professional financial cards
- Interactive financial charts
- Responsive desktop, tablet and mobile layouts

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | Web application framework |
| SQLite | Database management |
| HTML5 | Web page structure |
| CSS3 | User interface design |
| JavaScript | Interactive functionality |
| Chart.js | Financial visualization |
| Pandas | Data preprocessing |
| NumPy | Numerical calculations |
| Scikit-learn | Machine learning |
| Matplotlib | Model evaluation visualization |
| Joblib | Model persistence |
| Flask-Login | User authentication |
| Flask-WTF | CSRF protection |
| Git | Version control |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Web Dashboard]
    B --> C[Flask Application]
    C --> D[Authentication]
    C --> E[Financial Management]
    E --> F[SQLite Database]
    C --> G[Statistical Prediction]
    C --> H[Machine Learning Prediction]
    C --> I[Recommendations and Alerts]
    C --> J[CSV Bank Import]
    J --> F
    H --> K[Trained ML Model]
    C --> B
```

## Machine Learning Methodology

SmartSpend uses a Linear Regression model to estimate
final monthly spending based on cumulative financial
activity.

The dataset contains simulated financial transactions
covering 24 months.

### Dataset Information

| Parameter | Value |
|---|---:|
| Total historical months | 24 |
| Training months | 19 |
| Testing months | 5 |
| Training observations | 559 |
| Testing observations | 148 |
| Model | Linear Regression |
| Dataset type | Simulated |

The training and testing datasets are separated
chronologically to evaluate performance on later months.

### Input Features

- Month
- Day of the month
- Number of days in the month
- Remaining days
- Total spending
- Average daily spending
- Transaction count
- Food spending
- Shopping spending
- Transport spending
- Rent spending
- Entertainment spending
- Education spending
- Other spending

### Model Evaluation Results

| Metric | Statistical Model | Machine Learning |
|---|---:|---:|
| MAE (KRW) | 990,366.08 | 169,221.82 |
| RMSE (KRW) | 2,047,440.90 | 195,761.82 |
| R-squared | -54.6077 | 0.4916 |

### Performance Improvement

The machine learning model achieved an 82.91% reduction
in mean absolute prediction error compared with the
statistical baseline on the simulated test dataset.

These results demonstrate improved performance under
the experimental conditions. They do not establish
real-world prediction accuracy.

## Project Structure

```text
SmartSpend/
├── app.py
├── database.py
├── auth.py
├── auth_database.py
├── auth_routes.py
├── user_finance.py
├── prediction.py
├── ml_prediction.py
├── recommendations.py
├── alerts.py
├── bank_import.py
├── categorization.py
├── generate_dataset.py
├── preprocess_data.py
├── train_model.py
├── bank_data/
├── data/
├── models/
├── static/
│   └── css/
│       ├── dashboard.css
│       └── final_ui.css
├── templates/
├── test_auth.py
├── test_login.py
├── test_user_finance.py
├── test_user_bank.py
├── test_security.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

Clone the SmartSpend GitHub repository and open
the project folder in a terminal.

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

macOS or Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Generate a secret key

macOS or Linux:

```bash
export SMARTSPEND_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Windows PowerShell:

```powershell
$env:SMARTSPEND_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

Never publish your secret key.

### 6. Generate and train the model if required

```bash
python generate_dataset.py
python preprocess_data.py
python train_model.py
```

### 7. Run the application

```bash
python app.py
```

### 8. Open SmartSpend

Visit:

http://127.0.0.1:5001

Register a new account to start using the application.

## Testing

The following automated tests were successfully
completed during final project verification.

| Test Category | Passed Tests |
|---|---:|
| Registration | 10 |
| Login | 10 |
| Financial Management | 12 |
| Bank Integration | 12 |
| Security | 16 |
| Total | 60 |

The SQLite database integrity check also passed.

## Privacy and Security

Personal financial records, local databases, backups,
secret keys and virtual environments are excluded
from version control.

SmartSpend is currently a local development prototype.
Additional security measures are required before
production deployment.

## Limitations

- Machine learning uses simulated financial data.
- Real-world prediction accuracy requires further testing.
- Bank integration uses CSV files rather than live APIs.
- Recommendations are based on spending rules.
- Budget alerts are displayed within the application.
- The application is designed for local development.

## Future Improvements

- Real bank API integration
- Real-world financial dataset evaluation
- Advanced machine learning models
- Mobile application development
- Email and push notifications
- Recurring expense detection
- Savings goal management
- Multi-currency support
- Secure cloud deployment

## Conclusion

SmartSpend combines personal financial management,
interactive analytics, statistical forecasting and
machine learning to help users better understand
their spending behavior.

The project demonstrates the integration of web
development, database management, data science,
machine learning and application security.

## Academic Notice

This application was developed for educational and
academic purposes. Financial predictions are estimates
and should not be treated as professional financial advice.
