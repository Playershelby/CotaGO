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
            
            new_user = User(nome=nome, email=email, senha=senha)
            db.session.add(new_user)
            db.session.commit()
            
            # Check if username or email already exists
            existing_user = User.query.filter((User.username == nome) | (User.email == email)).first()
            if existing_user:
                if existing_user.username == nome:
                    return render_template('cadastro.html', error="Este nome de usuário já está em uso.", form_data=request.form)
                else:
                    return render_template('cadastro.html', error="Este email já está cadastrado.", form_data=request.form)

            
            # Add user to database
            new_user = User(username=nome, password=senha, email=email)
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
    
@user_bp.route('/')
def root():
    nome = session.get('user')
    return render_template('home.html', nome = nome)

@user_bp.route('/settings')
def settings():
    return render_template('settings.html')
