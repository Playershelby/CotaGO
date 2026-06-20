from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin

db = SQLAlchemy()


class Usuario(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False) # Nome completo do Usuario
    email = db.Column(db.String(100), unique=True, nullable=False) 
    password = db.Column(db.String(255), nullable=False)
    documents = db.relationship('UserDocument', backref='usuario', lazy=True)
    cpf = db.Column(db.String(14), unique=True, nullable=False) # CPF ou CNPJ
    tipo_documento = db.Column(db.String(4), nullable=False, default='CPF')  # CPF ou CNPJ
    data_nascimento = db.Column(db.Date, nullable=False)
    profile_pic = db.Column(db.String(255), nullable=True)
    balance = db.Column(db.Float, nullable=False, default=0.0)   # saldo em R$
    xp = db.Column(db.Integer, nullable=False, default=0)        # Pontos de experiência acumulados
    level = db.Column(db.Integer, nullable=False, default=1)     # Nível atual do usuário
    nick = db.Column(db.String(6), unique=False, nullable=False)  # Nickname
    agencia_enabled = db.Column(db.Boolean, nullable=False, default=False)  # compat legado
    access_mode = db.Column(db.String(20), nullable=False, default='COTADOR')  # COTADOR | AGENCIA | AMBOS
    codigo_recuperacao = db.Column(db.String(6), nullable=True)
    codigo_expiracao = db.Column(db.DateTime, nullable=True)

    # Ticket diário (persistência semanal)
    weekly_ticket_progress = db.Column(db.Integer, nullable=False, default=0)  # 0..7
    weekly_ticket_last_claim_date = db.Column(db.Date, nullable=True)
    weekly_ticket_week_start = db.Column(db.Date, nullable=True)  # Segunda-feira da semana de progresso
    weekly_ticket_bonus_claimed = db.Column(db.Boolean, nullable=False, default=False)

    def __init__(self, **kwargs):
        super(Usuario, self).__init__(**kwargs)

    @property
    def rank_position(self):
        # Admin root não aparece no rank
        count = Usuario.query.filter(
            Usuario.username != 'root',
            Usuario.nick.isnot(None),
            Usuario.nick != '',
            Usuario.xp > self.xp
        ).count()
        return count + 1

    __tablename__ = 'Usuario'

class UserDocument(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Usuario.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    path = db.Column(db.String(512), nullable=False)
    document_type = db.Column(db.String(10), nullable=True, default=None)  # RG, CNH, ou None
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, **kwargs):
        super(UserDocument, self).__init__(**kwargs)

    __tablename__ = 'UserDocument'

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('Usuario.id'), nullable=False)
    
    # Expandable row details
    amount = db.Column(db.Float, nullable=False)               # valor pago
    description = db.Column(db.String(255), nullable=True)    # ex.: "Recarga cartão"
    status = db.Column(db.String(20), nullable=False, default='completed')
    last4 = db.Column(db.String(4), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, **kwargs):
        super(Payment, self).__init__(**kwargs)

    __tablename__ = 'payments'

class CartaoSalvo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Usuario.id'), nullable=False)
    nome_cartao = db.Column(db.String(100), nullable=False)
    numero_cartao = db.Column(db.String(100), nullable=False) # In a real app this should be encrypted/tokenized
    validade = db.Column(db.String(5), nullable=False)
    cpf = db.Column(db.String(14), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    usuario = db.relationship('Usuario', backref='cartoes_salvos', lazy=True)
    
    def __init__(self, **kwargs):
        super(CartaoSalvo, self).__init__(**kwargs)

    __tablename__ = 'cartoes_salvos'

class Cotacao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agencia_id = db.Column(db.Integer, db.ForeignKey('Usuario.id'), nullable=False)
    origem = db.Column(db.String(100), nullable=False)
    destino = db.Column(db.String(100), nullable=False)
    data_ida = db.Column(db.Date, nullable=False)
    data_volta = db.Column(db.Date, nullable=True)
    adultos = db.Column(db.Integer, nullable=True, default=1)
    criancas = db.Column(db.Integer, nullable=True, default=0)
    bebes = db.Column(db.Integer, nullable=True, default=0)
    classe = db.Column(db.String(50), nullable=True)
    bagagens = db.Column(db.String(50), nullable=True)
    observacao = db.Column(db.Text, nullable=True)
    consolidadoras = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='pending')
    rating = db.Column(db.Float, nullable=True)
    is_archived = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, **kwargs):
        super(Cotacao, self).__init__(**kwargs)

    @property
    def passageiros(self):
        pax_list = []
        if self.adultos and self.adultos > 0:
            pax_list.append(f"{self.adultos} Adulto(s)")
        if self.criancas and self.criancas > 0:
            pax_list.append(f"{self.criancas} Criança(s)")
        if self.bebes and self.bebes > 0:
            pax_list.append(f"{self.bebes} Bebê(s)")
        return ", ".join(pax_list) if pax_list else "1 Adulto(s)"

    # Relationship to get agency details easily
    agencia = db.relationship('Usuario', foreign_keys=[agencia_id])
    respostas = db.relationship('CotacaoResposta', backref='cotacao', lazy=True, cascade="all, delete-orphan")
    
    __tablename__ = 'cotacoes'

class CotacaoResposta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cotacao_id = db.Column(db.Integer, db.ForeignKey('cotacoes.id'), nullable=False)
    cotador_id = db.Column(db.Integer, db.ForeignKey('Usuario.id'), nullable=False)
    tempo_cotacao_minutos = db.Column(db.Integer, nullable=True)
    valor_base = db.Column(db.Float, nullable=False)
    valor_final = db.Column(db.Float, nullable=False)
    comissao = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    cotador = db.relationship('Usuario', foreign_keys=[cotador_id])
    anexos = db.relationship('CotacaoAnexo', backref='resposta', lazy=True, cascade="all, delete-orphan")
    
    def __init__(self, **kwargs):
        super(CotacaoResposta, self).__init__(**kwargs)

    __tablename__ = 'cotacao_respostas'

class CotacaoAnexo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    resposta_id = db.Column(db.Integer, db.ForeignKey('cotacao_respostas.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    path = db.Column(db.String(512), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, **kwargs):
        super(CotacaoAnexo, self).__init__(**kwargs)

    __tablename__ = 'cotacao_anexos'

class CotacaoRecusada(db.Model):
    """Tracks quotes that a specific user has dismissed/refused.
    The quote remains visible to other users but disappears from this user's inbox."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Usuario.id'), nullable=False)
    cotacao_id = db.Column(db.Integer, db.ForeignKey('cotacoes.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    usuario = db.relationship('Usuario', foreign_keys=[user_id])
    cotacao = db.relationship('Cotacao', foreign_keys=[cotacao_id])

    def __init__(self, **kwargs):
        super(CotacaoRecusada, self).__init__(**kwargs)

    __tablename__ = 'cotacoes_recusadas'
    __table_args__ = (db.UniqueConstraint('user_id', 'cotacao_id', name='uq_user_cotacao_recusada'),)