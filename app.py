from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change this in production
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def home():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).limit(10).all()
    total = db.session.query(db.func.sum(Expense.amount)).filter(Expense.user_id == current_user.id).scalar() or 0
    return render_template('home.html', expenses=expenses, total=total)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('home'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    if request.method == 'POST':
        date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        amount = float(request.form['amount'])
        category = request.form['category']
        description = request.form['description']
        expense = Expense(date=date, amount=amount, category=category, description=description, user_id=current_user.id)
        db.session.add(expense)
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('add.html')

@app.route('/expenses')
@login_required
def view_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    return render_template('expenses.html', expenses=expenses)

@app.route('/analytics')
@login_required
def analytics():
    # Get selected month from query parameter, default to current month
    selected_month = request.args.get('month')

    # Get all available months for the dropdown
    available_months = db.session.query(
        db.func.strftime('%Y-%m', Expense.date).label('month')
    ).filter(Expense.user_id == current_user.id).group_by(db.func.strftime('%Y-%m', Expense.date)).order_by(db.func.strftime('%Y-%m', Expense.date).desc()).all()

    available_months = [m.month for m in available_months]

    # If no month selected, use the most recent month
    if not selected_month and available_months:
        selected_month = available_months[0]

    if selected_month:
        # Filter expenses for the selected month
        month_start = datetime.strptime(selected_month + '-01', '%Y-%m-%d').date()
        # Calculate next month
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1, day=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1, day=1)

        # Get expenses for selected month
        month_expenses = Expense.query.filter(
            Expense.user_id == current_user.id,
            Expense.date >= month_start,
            Expense.date < month_end
        ).order_by(Expense.date.desc()).all()

        # Get total by category for selected month
        categories = db.session.query(
            Expense.category, db.func.sum(Expense.amount)
        ).filter(
            Expense.user_id == current_user.id,
            Expense.date >= month_start,
            Expense.date < month_end
        ).group_by(Expense.category).all()

        # Get monthly total for selected month
        month_total = db.session.query(db.func.sum(Expense.amount)).filter(
            Expense.user_id == current_user.id,
            Expense.date >= month_start,
            Expense.date < month_end
        ).scalar() or 0

        # Get overall total
        overall_total = db.session.query(db.func.sum(Expense.amount)).filter(Expense.user_id == current_user.id).scalar() or 0

        return render_template('analytics.html',
                             categories=categories,
                             month_expenses=month_expenses,
                             month_total=month_total,
                             overall_total=overall_total,
                             selected_month=selected_month,
                             available_months=available_months)
    else:
        # No expenses yet
        return render_template('analytics.html',
                             categories=[],
                             month_expenses=[],
                             month_total=0,
                             overall_total=0,
                             selected_month=None,
                             available_months=[])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # Bind to all interfaces so the app is reachable from localhost and local network
    app.run(host='0.0.0.0', port=5000, debug=True)