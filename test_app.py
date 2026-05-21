import os
import unittest
from unittest.mock import patch
from datetime import datetime, date

# Set testing configuration variables before importing app
os.environ['TESTING'] = 'True'

from app import app, db
from models.user import Usuario, Cotacao, Payment, CartaoSalvo, CotacaoResposta, CotacaoRecusada

class CotaGOTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['SECRET_KEY'] = 'testsecret'
        
        self.client = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
        
        db.drop_all()
        db.create_all()
        
        # Disable redirects so we can inspect status codes easier, but we will handle them
        
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    @patch('controllers.user_controllers.enviar_email_boas_vindas')
    def test_registration_and_login(self, mock_email):
        # Test GET registration page
        response = self.client.get('/auth/register')
        self.assertEqual(response.status_code, 200)
        
        # Test POST registration
        reg_data = {
            'nomeForm': 'TestUser',
            'senhaForm': 'password123',
            'confirmarSenhaForm': 'password123',
            'emailForm': 'testuser@example.com',
            'cpfForm': '12345678901',
            'dataNascimentoForm': '1995-05-15'
        }
        response = self.client.post('/auth/register', data=reg_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        mock_email.assert_called_once_with('testuser@example.com', 'TestUser')
        
        # Verify user was created in DB
        user = Usuario.query.filter_by(username='TestUser').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.email, 'testuser@example.com')
        self.assertEqual(user.cpf, '12345678901')
        self.assertEqual(user.nick, 'TESTUS')  # First 6 letters uppercase
        
        # Test duplicate CPF
        response = self.client.post('/auth/register', data={
            'nomeForm': 'AnotherUser',
            'senhaForm': 'password123',
            'confirmarSenhaForm': 'password123',
            'emailForm': 'another@example.com',
            'cpfForm': '12345678901',  # same CPF
            'dataNascimentoForm': '1995-05-15'
        })
        self.assertIn(b'CPF j\xc3\xa1 registrado', response.data) # "CPF já registrado"
        
        # Test duplicate Email
        response = self.client.post('/auth/register', data={
            'nomeForm': 'AnotherUser2',
            'senhaForm': 'password123',
            'confirmarSenhaForm': 'password123',
            'emailForm': 'testuser@example.com',  # same Email
            'cpfForm': '98765432109',
            'dataNascimentoForm': '1995-05-15'
        })
        self.assertIn(b'Email j\xc3\xa1 registrado', response.data) # "Email já registrado"
        
        # Test Login
        # Login page GET
        response = self.client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
        
        # Login POST correct
        response = self.client.post('/auth/login', data={
            'nome': 'TestUser',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('dashboard', response.request.path)
        
        # Logout
        response = self.client.get('/auth/logout', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Login POST incorrect
        response = self.client.post('/auth/login', data={
            'nome': 'TestUser',
            'password': 'wrongpassword'
        })
        self.assertIn(b'Nome de usu\xc3\xa1rio ou senha incorretos', response.data)

    def login_helper(self, username, password):
        return self.client.post('/auth/login', data={
            'nome': username,
            'password': password
        }, follow_redirects=True)

    @patch('controllers.user_controllers.enviar_email_boas_vindas')
    def test_payments(self, mock_email):
        # Register user
        reg_data = {
            'nomeForm': 'PaymentUser',
            'senhaForm': 'password123',
            'confirmarSenhaForm': 'password123',
            'emailForm': 'payment@example.com',
            'cpfForm': '11122233344',
            'dataNascimentoForm': '1990-01-01'
        }
        self.client.post('/auth/register', data=reg_data, follow_redirects=True)
        
        # Log in
        self.login_helper('PaymentUser', 'password123')
        
        # Verify initial balance is 0.0
        user = Usuario.query.filter_by(username='PaymentUser').first()
        self.assertEqual(user.balance, 0.0)
        
        # Process payment (add balance)
        pay_data = {
            'nome_cartao': 'Payment User Card',
            'numero_cartao': '1234 5678 1234 5678',
            'validade': '12/30',
            'cvc': '123',
            'cpf': '11122233344',
            'valor': '150,50',
            'salvar_cartao': 'on'
        }
        response = self.client.post('/user/processar_pagamento', data=pay_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Verify balance updated in DB
        db.session.refresh(user)
        self.assertEqual(user.balance, 150.50)
        
        # Verify payment recorded in DB
        payment = Payment.query.filter_by(user_id=user.id).first()
        self.assertIsNotNone(payment)
        self.assertEqual(payment.amount, 150.50)
        self.assertEqual(payment.last4, '5678')
        
        # Verify card saved
        card = CartaoSalvo.query.filter_by(user_id=user.id).first()
        self.assertIsNotNone(card)
        self.assertEqual(card.nome_cartao, 'Payment User Card')
        self.assertEqual(card.numero_cartao, '1234567812345678')
        
        # Delete saved card
        response = self.client.post('/user/remover_cartao_salvo', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        card_deleted = CartaoSalvo.query.filter_by(user_id=user.id).first()
        self.assertIsNone(card_deleted)

    @patch('controllers.user_controllers.enviar_email_boas_vindas')
    def test_quotes_and_radar(self, mock_email):
        # Setup two users: Agency user (to request) and Quoter user (to respond)
        reg_agency = {
            'nomeForm': 'AgencyUser',
            'senhaForm': 'pass',
            'confirmarSenhaForm': 'pass',
            'emailForm': 'agency@example.com',
            'cpfForm': '11111111111',
            'dataNascimentoForm': '1990-01-01'
        }
        reg_quoter = {
            'nomeForm': 'QuoterUser',
            'senhaForm': 'pass',
            'confirmarSenhaForm': 'pass',
            'emailForm': 'quoter@example.com',
            'cpfForm': '22222222222',
            'dataNascimentoForm': '1990-01-01'
        }
        self.client.post('/auth/register', data=reg_agency, follow_redirects=True)
        self.client.post('/auth/register', data=reg_quoter, follow_redirects=True)
        
        agency = Usuario.query.filter_by(username='AgencyUser').first()
        quoter = Usuario.query.filter_by(username='QuoterUser').first()
        
        # Give AgencyUser some balance
        agency.balance = 50.0
        db.session.commit()
        
        # Log in as AgencyUser
        self.login_helper('AgencyUser', 'pass')
        
        # Request a new quote
        quote_data = {
            'preco_cotacao': '10.0',
            'origem': 'GRU',
            'destino': 'JFK',
            'data_ida': '2026-06-15',
            'data_volta': '2026-06-30',
            'adultos': '2',
            'criancas': '1',
            'bebes': '0',
            'classe': 'Executiva',
            'bagagens': '23kg',
            'observacao': 'Voo noturno se possível'
        }
        response = self.client.post('/user/nova_cotacao', data=quote_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Verify quote created
        quote = Cotacao.query.filter_by(agencia_id=agency.id).first()
        self.assertIsNotNone(quote)
        self.assertEqual(quote.origem, 'GRU')
        self.assertEqual(quote.destino, 'JFK')
        self.assertEqual(quote.status, 'pending')
        self.assertEqual(quote.adultos, 2)
        
        # Verify passageiros property formats correctly
        self.assertEqual(quote.passageiros, '2 Adulto(s), 1 Criança(s)')
        
        # Verify balance debited
        db.session.refresh(agency)
        self.assertEqual(agency.balance, 40.0)
        
        # Log out AgencyUser and log in QuoterUser
        self.client.get('/auth/logout')
        self.login_helper('QuoterUser', 'pass')
        
        # Test Radar API
        response = self.client.get('/user/api/novas_cotacoes')
        self.assertEqual(response.status_code, 200)
        self.assertIn(quote.id, response.json['ids'])
        
        # Accept Quote
        response = self.client.post(f'/user/aceitar_cotacao/{quote.id}')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json['success'])
        
        db.session.refresh(quote)
        self.assertEqual(quote.status, 'accepted')
        
        # Respond to Quote
        import io
        response = self.client.post(
            f'/user/responder_cotacao/{quote.id}',
            data={
                'valor_base': '1500.00',
                'anexos': (io.BytesIO(b"dummy pdf content"), 'test.pdf')
            },
            content_type='multipart/form-data',
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        
        db.session.refresh(quote)
        self.assertEqual(quote.status, 'answered')
        
        # Verify response in DB
        res = CotacaoResposta.query.filter_by(cotacao_id=quote.id).first()
        self.assertIsNotNone(res)
        self.assertEqual(res.valor_base, 1500.00)
        self.assertEqual(res.cotador_id, quoter.id)
        
        # Log out Quoter and log in Agency to test PDF export
        self.client.get('/auth/logout')
        self.login_helper('AgencyUser', 'pass')
        
        response = self.client.get(f'/user/exportar_cotacao_pdf/{quote.id}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/pdf')
        self.assertTrue(len(response.data) > 0)
        
        # Test quote evaluation (rating)
        response = self.client.post(f'/user/avaliar_cotacao/{quote.id}', data={'rating': '5'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        db.session.refresh(quote)
        self.assertEqual(quote.rating, 5.0)
        
        # Verify quoter got XP
        db.session.refresh(quoter)
        self.assertEqual(quoter.xp, 5)
        self.assertEqual(quoter.level, 1)

    @patch('controllers.user_controllers.enviar_email_boas_vindas')
    def test_quote_refuse_and_cancel_acceptance(self, mock_email):
        # Create users
        reg_agency = {
            'nomeForm': 'AgencyUser2',
            'senhaForm': 'pass',
            'confirmarSenhaForm': 'pass',
            'emailForm': 'agency2@example.com',
            'cpfForm': '33333333333',
            'dataNascimentoForm': '1990-01-01'
        }
        reg_quoter = {
            'nomeForm': 'QuoterUser2',
            'senhaForm': 'pass',
            'confirmarSenhaForm': 'pass',
            'emailForm': 'quoter2@example.com',
            'cpfForm': '44444444444',
            'dataNascimentoForm': '1990-01-01'
        }
        self.client.post('/auth/register', data=reg_agency, follow_redirects=True)
        self.client.post('/auth/register', data=reg_quoter, follow_redirects=True)
        
        agency = Usuario.query.filter_by(username='AgencyUser2').first()
        quoter = Usuario.query.filter_by(username='QuoterUser2').first()
        
        # Set quoter initial XP
        quoter.xp = 10
        quoter.level = 1
        db.session.commit()
        
        # Create quote
        quote = Cotacao(agencia_id=agency.id, origem='GRU', destino='MIA', data_ida=date(2026, 7, 10), status='pending')
        db.session.add(quote)
        db.session.commit()
        
        # Log in as Quoter
        self.login_helper('QuoterUser2', 'pass')
        
        # Refuse Quote
        response = self.client.post(f'/user/recusar_cotacao/{quote.id}')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json['success'])
        
        # Check that it is refused in DB
        refusal = CotacaoRecusada.query.filter_by(user_id=quoter.id, cotacao_id=quote.id).first()
        self.assertIsNotNone(refusal)
        
        # Accept Quote (should fail if it's already answered, but here status is pending, so it succeeds)
        response = self.client.post(f'/user/aceitar_cotacao/{quote.id}')
        self.assertEqual(response.status_code, 200)
        
        db.session.refresh(quote)
        self.assertEqual(quote.status, 'accepted')
        
        # Cancel acceptance (should penalize 1 XP)
        response = self.client.post(f'/user/cancelar_cotacao_aceita/{quote.id}')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json['success'])
        
        db.session.refresh(quote)
        self.assertEqual(quote.status, 'pending')
        
        db.session.refresh(quoter)
        self.assertEqual(quoter.xp, 9)  # 10 - 1

if __name__ == '__main__':
    unittest.main()
