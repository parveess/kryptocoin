from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Watchlist
from app.utils.crypto_api import fetch_top_coins, fetch_coin_details

main = Blueprint('main', __name__)

@main.route('/')
def index():
    coins = fetch_top_coins(per_page=20)
    return render_template('index.html', coins=coins)

@main.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter((User.username == username) | (User.email == email)).first()
        if user:
            flash('Email or username already exists')
            return redirect(url_for('main.signup'))
        
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('main.dashboard'))
    
    return render_template('signup.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            flash('Please check your login details and try again.')
            return redirect(url_for('main.login'))
        
        login_user(user, remember=remember)
        return redirect(url_for('main.dashboard'))
    
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@main.route('/dashboard')
@login_required
def dashboard():
    watchlist_items = Watchlist.query.filter_by(user_id=current_user.id).all()
    coin_ids = [item.coin_id for item in watchlist_items]
    watchlist_data = fetch_coin_details(coin_ids) if coin_ids else []
    return render_template('dashboard.html', watchlist=watchlist_data)

@main.route('/add_to_watchlist', methods=['POST'])
@login_required
def add_to_watchlist():
    coin_id = request.json.get('coin_id')
    coin_symbol = request.json.get('coin_symbol')
    coin_name = request.json.get('coin_name')
    
    existing = Watchlist.query.filter_by(user_id=current_user.id, coin_id=coin_id).first()
    if not existing:
        item = Watchlist(user_id=current_user.id, coin_id=coin_id, coin_symbol=coin_symbol, coin_name=coin_name)
        db.session.add(item)
        db.session.commit()
        return jsonify({"message": "Added to watchlist"}), 201
    return jsonify({"message": "Already in watchlist"}), 200

@main.route('/remove_from_watchlist', methods=['POST'])
@login_required
def remove_from_watchlist():
    coin_id = request.json.get('coin_id')
    item = Watchlist.query.filter_by(user_id=current_user.id, coin_id=coin_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
        return jsonify({"message": "Removed from watchlist"}), 200
    return jsonify({"message": "Not found"}), 404
