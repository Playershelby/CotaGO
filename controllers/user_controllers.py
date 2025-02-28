from flask import render_template, request, redirect, url_for, Blueprint, session
from models.user import db, User
import os
import time

user_bp = Blueprint('user', __name__, template_folder=os.path.join('views', 'templates'))

class UserController:
    @staticmethod
    def index():
        return render_template('index.html')
    
    @staticmethod
    def register():
        if request.method == 'POST':
            nome = request.form.get('nomeForm')
            email = request.form.get('emailForm')
            senha = request.form.get('senhaForm')
            
            # Check if username or email already exists
            existing_user = User.query.filter((User.username == nome) | (User.email == email)).first()
            if existing_user:
                if existing_user.username == nome:
                    return render_template('cadastro.html', error="Este nome de usuário já está em uso.", form_data=request.form)
                if existing_user.email == email:
                    return render_template('cadastro.html', error="Este email já está cadastrado.", form_data=request.form)

            # Add user to database
            new_user = User(username=nome, email=email, password=senha)
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('user.redirect_to_home'))
        return render_template('cadastro.html')

    @staticmethod
    def process():
        time.sleep(5) 
        return "Processo concluído!"

@user_bp.route('/redirect', methods=['GET', 'POST'])
def redirect_to_home():
    return render_template('redirect.html')

@user_bp.route('/login', methods=['POST'])
def login():
    nome = request.form.get('nome')
    senha = request.form.get('password')
    
    user = User.query.filter_by(username=nome, password=senha).first()
    if user:
        session['user'] = user.username  # Store user info in session
        return redirect(url_for('user.user_home'))
    else:
        return render_template('index.html', error="Credenciais inválidas.")

@user_bp.route('/')
def root():
    nome = session.get('user')
    return render_template('home.html', nome=nome)

@user_bp.route('/user', endpoint='user_home')  # Renamed endpoint
def user_home():  # Renamed function
    return render_template('home.html')

@user_bp.route('/settings')
def settings():
    return render_template('settings.html')
