from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, url_for, flash
from datetime import datetime
from flask_login import LoginManager
import os
from controllers.user_controllers import user_bp, auth_bp
from config import config
from models.user import db, Usuario
from check_dependencies import configure_tesseract, print_dependency_report

app = Flask(__name__, 
            template_folder=os.path.join('views', 'templates'),
            static_folder=os.path.join('views', 'static'))            
app.config.from_object(config)
app.secret_key = 'abc123'
db.init_app(app)

# Configurar Tesseract OCR e verificar dependências
print_dependency_report()
configure_tesseract()

lm = LoginManager(app)
lm.login_view = 'auth.login'

with app.app_context():
    db.create_all()

@lm.user_loader
def load_user(user_id):
    return db.session.query(Usuario).filter_by(id=user_id).first()

@app.route('/')
def index():
    #captura o horario atual.
    agora = datetime.now().strftime("%H:%M:%S")
    #Incluir o tempo na mensagem flash
    flash(f'Ação realizada ás {agora}')
    return render_template('index.html')

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(user_bp, url_prefix='/user')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
