from app import app
from models.user import db, Payment, Usuario

with app.app_context():
    u = Usuario.query.first()
    if u:
        p1 = Payment(username=u.username, user_id=u.id, amount=150.0, description='Pacote Ouro', status='completed', last4='1234')
        p2 = Payment(username=u.username, user_id=u.id, amount=300.0, description='Passagem Aérea VIP', status='pending', last4='5678')
        db.session.add_all([p1, p2])
        db.session.commit()
        print('Pagamentos dummy adicionados')
    else:
        print('Nenhum usuario encontrado para adicionar pagamentos.')
