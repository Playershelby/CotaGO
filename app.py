from flask import Flask, render_template, request, url_for, redirect 
import os
from controllers.user_controllers import user_bp
from config import config
from controllers.user_controllers import UserController
from models.user import db
from markupsafe import escape
import time

app = Flask(__name__, 
            template_folder=os.path.join('views', 'templates'),
            static_folder=os.path.join('views', 'static'))

app.config.from_object(config)
app.secret_key = 'abc123'

#Banco de Dados
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/process', methods=['GET'])
def process():
    return "Process completed successfully"

app.add_url_rule('/', 'index', UserController.index)



app.add_url_rule('/register', 'register', UserController.register, methods=['GET', 'POST'])
# Registering the blueprint
app.register_blueprint(user_bp, url_prefix='/user')

if __name__ == '__main__':
    app.run(debug=True)
