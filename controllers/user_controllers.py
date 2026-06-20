from flask import flash, render_template, request, redirect, url_for, Blueprint, jsonify, send_from_directory, current_app, send_file, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
from flask_login import login_user, logout_user, current_user, login_required
from models.user import Payment, Usuario, UserDocument, Cotacao, CartaoSalvo, CotacaoResposta, CotacaoRecusada, db
from utils.document_validator import validate_and_log_document
import os
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import random
import io
import threading
from fpdf import FPDF

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'user_documents')
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'pdf'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def enviar_email_boas_vindas(destinatario, nome):
    remetente = os.getenv('MAIL_USERNAME') or current_app.config.get('MAIL_USERNAME')
    senha = os.getenv('MAIL_PASSWORD') or current_app.config.get('MAIL_PASSWORD')
    
    if not remetente or not senha:
        print("Aviso: Credenciais de e-mail (MAIL_USERNAME/MAIL_PASSWORD) não configuradas no .env ou na configuração do aplicativo. Ignorando envio real.")
        return
        
    msg = MIMEMultipart('related')
    msg['From'] = remetente
    msg['To'] = destinatario
    msg['Subject'] = "Bem-vindo ao CotaGO!"
    
    msg_alternative = MIMEMultipart('alternative')
    msg.attach(msg_alternative)
    
    corpo_texto = f"Olá {nome},\n\nSeu cadastro no CotaGO foi realizado com sucesso!\nEstamos muito felizes em ter você conosco.\n\nAtenciosamente,\nEquipe CotaGO"
    msg_alternative.attach(MIMEText(corpo_texto, 'plain', 'utf-8'))
    
    corpo_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6; text-align: center;">
        <div style="background-color: #f4f4f4; padding: 20px; border-radius: 8px; max-width: 600px; margin: 0 auto; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <img src="cid:logogo" alt="Logo CotaGO" style="max-width: 200px; margin-bottom: 20px;">
            <h2 style="color: #061F40;">Olá, {nome}!</h2>
            <p>Seu cadastro no <strong>CotaGO</strong> foi realizado com sucesso!</p>
            <p>Estamos muito felizes em ter você conosco. Nossa plataforma foi feita para simplificar suas cotações e te conectar às melhores opções.</p>
            <br>
            <p>Atenciosamente,<br><strong>Equipe CotaGO</strong></p>
        </div>
    </body>
    </html>
    """
    msg_alternative.attach(MIMEText(corpo_html, 'html', 'utf-8'))
    
    logo_path = os.path.join(BASE_DIR, 'views', 'static', 'img', 'LogoGO.png')
    if os.path.exists(logo_path):
        with open(logo_path, 'rb') as f:
            img_data = f.read()
        image = MIMEImage(img_data, name=os.path.basename(logo_path))
        image.add_header('Content-ID', '<logogo>')
        image.add_header('Content-Disposition', 'inline', filename=os.path.basename(logo_path))
        msg.attach(image)
    
    server = None
    try:
        # Usando servidor SMTP do Gmail
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(remetente, senha)
        server.send_message(msg)
        print(f"E-mail de boas-vindas enviado com sucesso para: {destinatario}")
    except Exception as e:
        print(f"Erro ao tentar enviar e-mail de boas-vindas para {destinatario}: {e}")
    finally:
        if server:
            try:
                server.quit()
            except Exception:
                pass

def enviar_email_em_background(func, *args, **kwargs):
    app = current_app._get_current_object()
    def task():
        with app.app_context():
            func(*args, **kwargs)
    thread = threading.Thread(target=task, daemon=True)
    thread.start()

def enviar_email_redefinicao_senha(destinatario, nome, codigo):
    remetente = os.getenv('MAIL_USERNAME') or current_app.config.get('MAIL_USERNAME')
    senha = os.getenv('MAIL_PASSWORD') or current_app.config.get('MAIL_PASSWORD')
    
    if not remetente or not senha:
        print("Aviso: Credenciais de e-mail (MAIL_USERNAME/MAIL_PASSWORD) não configuradas no .env ou na configuração do aplicativo. Ignorando envio real.")
        return
        
    msg = MIMEMultipart('related')
    msg['From'] = remetente
    msg['To'] = destinatario
    msg['Subject'] = "CotaGO - Redefinição de Senha"
    
    msg_alternative = MIMEMultipart('alternative')
    msg.attach(msg_alternative)
    
    corpo_texto = f"Olá {nome},\n\nRecebemos uma solicitação de redefinição de senha para sua conta no CotaGO.\n\nSeu código de redefinição é: {codigo}\n\nEste código é resetado a cada 30 segundos.\n\nAtenciosamente,\nEquipe CotaGO"
    msg_alternative.attach(MIMEText(corpo_texto, 'plain', 'utf-8'))
    
    corpo_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6; text-align: center;">
        <div style="background-color: #f4f4f4; padding: 20px; border-radius: 8px; max-width: 600px; margin: 0 auto; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <img src="cid:logogo" alt="Logo CotaGO" style="max-width: 200px; margin-bottom: 20px;">
            <h2 style="color: #061F40;">Olá, {nome}!</h2>
            <p>Recebemos uma solicitação de redefinição de senha para sua conta no <strong>CotaGO</strong>.</p>
            <p>Seu código de redefinição é:</p>
            <div style="font-size: 24px; font-weight: bold; letter-spacing: 2px; color: #6366f1; background: #fff; padding: 10px 20px; display: inline-block; border-radius: 6px; margin: 15px 0; border: 1px dashed #6366f1;">
                {codigo}
            </div>
            <p style="font-size: 12px; color: #666;">Este código é resetado a cada 30 segundos. Se você não solicitou essa redefinição, por favor ignore este e-mail.</p>
            <br>
            <p>Atenciosamente,<br><strong>Equipe CotaGO</strong></p>
        </div>
    </body>
    </html>
    """
    msg_alternative.attach(MIMEText(corpo_html, 'html', 'utf-8'))
    
    logo_path = os.path.join(BASE_DIR, 'views', 'static', 'img', 'LogoGO.png')
    if os.path.exists(logo_path):
        with open(logo_path, 'rb') as f:
            img_data = f.read()
        image = MIMEImage(img_data, name=os.path.basename(logo_path))
        image.add_header('Content-ID', '<logogo>')
        image.add_header('Content-Disposition', 'inline', filename=os.path.basename(logo_path))
        msg.attach(image)
    
    server = None
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(remetente, senha)
        server.send_message(msg)
        print(f"E-mail de redefinição de senha enviado com sucesso para: {destinatario}. Código gerado: {codigo}")
    except Exception as e:
        print(f"Erro ao tentar enviar e-mail de redefinição para {destinatario}: {e}")
    finally:
        if server:
            try:
                server.quit()
            except Exception:
                pass

auth_bp = Blueprint('auth', __name__, template_folder='templates')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome = request.form['nome']
        senha = request.form['password']
        
        user = Usuario.query.filter_by(username=nome).first()
        if user and check_password_hash(user.password, senha):
            login_user(user)
            session['just_logged_in'] = True
            agora = datetime.now().strftime("%H:%M:%S")
            flash(f'Login realizado ás {agora}')
            
            if user.username == 'root':
                return redirect(url_for('user.admSecret'))

            user_mode = (getattr(user, 'access_mode', None) or '').upper()
            if user_mode == 'AGENCIA':
                return redirect(url_for('user.dashagencia'))

            # COTADOR e AMBOS iniciam em dashboard de cotador
            return redirect(url_for('user.dashboard'))
        else:
            return render_template('index.html', error='Nome de usuário ou senha incorretos')
        
    return render_template('index.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    agora = datetime.now().strftime("%H:%M:%S")
    flash(f'Você deslogou com sucesso! {agora}')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('cadastro.html')
    
    nome_usuario = request.form['nomeForm']
    senha = request.form['senhaForm']
    confirmar_senha = request.form['confirmarSenhaForm']
    email = request.form['emailForm']
    doc = request.files.get('documentoForm')
    cpf_cnpj = request.form['cpfForm']
    data_nascimento = request.form['dataNascimentoForm']

    # ===== REMOVE CARACTERES ESPECIAIS DO CPF/CNPJ =====
    cpf_cnpj_clean = cpf_cnpj.replace('.', '').replace('-', '').replace('/', '')
    
    # ===== DETERMINA O TIPO DE DOCUMENTO E VALIDA =====
    tipo_documento = None
    if len(cpf_cnpj_clean) == 11:
        tipo_documento = 'CPF'
    elif len(cpf_cnpj_clean) == 14:
        tipo_documento = 'CNPJ'
    else:
        return render_template('cadastro.html', error='CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos')
    
    # ===== VALIDAÇÕES INICIAIS =====
    if Usuario.query.filter_by(username=nome_usuario).first():
        return render_template('cadastro.html', error='Nome de usuário já registrado')
    if Usuario.query.filter_by(cpf=cpf_cnpj_clean).first():
        tipo_doc_existente = Usuario.query.filter_by(cpf=cpf_cnpj_clean).first().tipo_documento
        return render_template('cadastro.html', error=f'{tipo_doc_existente} já registrado')
    if data_nascimento:
        try:
            data_nascimento = datetime.strptime(data_nascimento, '%Y-%m-%d').date()
        except ValueError:
            return render_template('cadastro.html', error='Data de nascimento inválida')
    if senha != confirmar_senha:
        return render_template('cadastro.html', error='As senhas não coincidem')
    if Usuario.query.filter_by(email=email).first():
        return render_template('cadastro.html', error='Email já registrado')

    # ===== VALIDAÇÃO DO DOCUMENTO (ANTES DE CRIAR O USUÁRIO) =====
    document_type = None
    document_filename = None
    document_path = None
    
    if doc and doc.filename != '':
        filename = secure_filename(doc.filename)
        
        # Verifica se o tipo de arquivo é permitido
        if not allowed_file(filename):
            return render_template('cadastro.html', error='Tipo de arquivo não permitido. Use: jpg, jpeg, png, gif ou pdf')
        
        timestamp = str(int(time.time()))
        unique_filename = f"{timestamp}_{filename}"
        save_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        doc.save(save_path)
        
        # Valida o documento de acordo com o tipo (CPF -> RG/CNH, CNPJ -> MEI/CNPJ)
        validation_result = validate_and_log_document(save_path, expected_document_type=tipo_documento)
        
        if not validation_result['valid']:
            # Remove o arquivo se não for válido
            try:
                os.remove(save_path)
            except Exception as e:
                print(f"Erro ao remover arquivo inválido: {e}")
            
            # Retorna erro com mensagem específica (ANTES DE CRIAR O USUÁRIO)
            error_message = validation_result['message']
            return render_template('cadastro.html', error=error_message)
        
        # Documento validado com sucesso
        document_type = validation_result['document_type']
        document_filename = filename
        document_path = save_path

    # ===== DETERMINA STATUS DE CONTA COM BASE NO TIPO CADASTRADO =====
    agencia_enabled = (tipo_documento == 'CNPJ')  # compat legado
    access_mode = 'AGENCIA' if tipo_documento == 'CNPJ' else 'COTADOR'

    # ===== CRIAR USUÁRIO APENAS APÓS VALIDAÇÃO DO DOCUMENTO =====
    novo_usuario = Usuario(
        username=nome_usuario,
        cpf=cpf_cnpj_clean,
        tipo_documento=tipo_documento,
        data_nascimento=data_nascimento,
        email=email, 
        password=generate_password_hash(senha),
        nick=nome_usuario[:6].upper(),
        agencia_enabled=agencia_enabled,
        access_mode=access_mode
    )
    db.session.add(novo_usuario)
    db.session.commit()
    
    # ===== SALVAR DOCUMENTO (SE FOI VALIDADO) =====
    if document_path:
        documento = UserDocument(
            user_id=novo_usuario.id, 
            filename=document_filename, 
            path=document_path,
            document_type=document_type
        )
        db.session.add(documento)
        db.session.commit()
    
    # Envia o e-mail de boas-vindas em segundo plano para não atrasar o cadastro
    tipo_usuario = 'Agência' if agencia_enabled else 'Cotador'
    enviar_email_em_background(enviar_email_boas_vindas, email, nome_usuario)

    agora = datetime.now().strftime("%H:%M:%S")
    flash(f'Cadastro realizado com sucesso como {tipo_usuario}! {agora}')
    return redirect(url_for('auth.login'))

user_bp = Blueprint('user', __name__, template_folder='templates')

@user_bp.route('/esqueceu_senha', methods=['GET', 'POST'])
def esqueceu_senha():
    if request.method == 'POST':
        email = request.form['email']
        user = Usuario.query.filter_by(email=email).first()
        if user:
            # Gera código numérico de 6 dígitos
            codigo = ''.join(random.choices('0123456789', k=6))
            user.codigo_recuperacao = codigo
            user.codigo_expiracao = datetime.utcnow() + timedelta(seconds=30)
            db.session.commit()
            
            # Envia o e-mail de redefinição de senha em segundo plano
            enviar_email_em_background(enviar_email_redefinicao_senha, email, user.username, codigo)
            flash('Verifique seu e-mail para obter o código de redefinição!', 'success')
            return redirect(url_for('user.redPassword'))
        else:
            flash('Email não encontrado!', 'error')
    return render_template('esqueceu_senha.html')

@user_bp.route('/redPassword', methods=['GET', 'POST'])
def redPassword():
    if request.method == 'POST':
        codigo = request.form['codigo']
        senha = request.form['password']
        confirmar_senha = request.form['confirm_password']
        if senha != confirmar_senha:
            flash('As senhas não coincidem!', 'error')
            return redirect(url_for('user.redPassword'))
            
        user = Usuario.query.filter_by(codigo_recuperacao=codigo).first()
        if user and user.codigo_expiracao and user.codigo_expiracao > datetime.utcnow():
            user.password = generate_password_hash(senha)
            user.codigo_recuperacao = None
            user.codigo_expiracao = None
            db.session.commit()
            flash('Senha redefinida com sucesso!', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Código inválido ou expirado!', 'error')
    return render_template('redPassword.html')

@user_bp.route('/dashboard')
@login_required
def dashboard():
    user_mode = (getattr(current_user, 'access_mode', None) or '').upper()
    if user_mode == 'AGENCIA':
        flash('Sua conta é somente agência.', 'error')
        return redirect(url_for('user.dashagencia'))
    user = current_user
    documents = [{
        'id': doc.id,
        'filename': doc.filename,
        'upload_date': doc.upload_date.strftime('%Y-%m-%d %H:%M:%S'),
        'download_url': url_for('user.download_document', doc_id=doc.id)
    } for doc in user.documents]
    
    ids_recusadas = [r.cotacao_id for r in CotacaoRecusada.query.filter_by(user_id=user.id).all()]
    minhas_aceitas_ids = session.get('accepted_quotes', [])
    
    if minhas_aceitas_ids:
        condition = db.or_(
            Cotacao.status == 'pending',
            db.and_(Cotacao.status == 'accepted', Cotacao.id.in_(minhas_aceitas_ids))
        )
    else:
        condition = Cotacao.status == 'pending'
        
    query = Cotacao.query.filter(condition)
    
    if ids_recusadas:
        query = query.filter(Cotacao.id.notin_(ids_recusadas))
        
    pending_quotes = query.order_by(Cotacao.created_at.desc()).all()
    
    if session.pop('just_logged_in', False):
        flash(f'Bem-vindo(a) {user.username}!')
        if pending_quotes:
            flash(f'Você tem {len(pending_quotes)} nova(s) cotação(ões) aguardando resposta!', 'info')
            
    # Obter os maiores pontuadores (XP) que possuem nick e não são usuários somente agência
    top_users = Usuario.query.filter(
        Usuario.nick.isnot(None),
        Usuario.nick != '',
        Usuario.username != 'root',
        db.func.upper(db.func.coalesce(Usuario.access_mode, '')) != 'AGENCIA'
    ).order_by(Usuario.xp.desc()).limit(50).all()
        
    return render_template('user_dashboard.html', user=user, documents=documents, pending_quotes=pending_quotes, top_users=top_users)

@user_bp.route('/dashagencia')
@login_required
def dashagencia():
    user_mode = (getattr(current_user, 'access_mode', None) or '').upper()
    if user_mode == 'COTADOR':
        flash('Sua conta é somente cotador.', 'error')
        return redirect(url_for('user.dashboard'))
    user = current_user
    documents = [{
        'id': doc.id,
        'filename': doc.filename,
        'upload_date': doc.upload_date.strftime('%Y-%m-%d %H:%M:%S'),
        'download_url': url_for('user.download_document', doc_id=doc.id)
    } for doc in user.documents]
    
    # Retrieve user's payments using username
    payments = Payment.query.filter_by(username=user.username).order_by(Payment.created_at.desc()).all()

    # Retrieve user's quotes
    cotacoes = Cotacao.query.filter_by(agencia_id=user.id, is_archived=False).order_by(Cotacao.created_at.desc()).all()

    if session.pop('just_logged_in', False):
        flash(f'Bem-vindo(a) {user.username}!')   
    return render_template('dash_agencia.html', user=user, documents=documents, payments=payments, cotacoes=cotacoes)

@user_bp.route('/limpar_historico_cotacoes', methods=['POST'])
@login_required
def limpar_historico_cotacoes():
    try:
        # Pega todas as cotações solicitadas pela agência/usuário atual
        cotacoes = Cotacao.query.filter_by(agencia_id=current_user.id).all()
        for cotacao in cotacoes:
            cotacao.is_archived = True
            
        db.session.commit()
        flash('Histórico de cotações limpo com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Erro ao limpar histórico de cotações.', 'error')
        
    return redirect(url_for('user.dashagencia'))

@user_bp.route('/nova_cotacao', methods=['POST'])
@login_required
def nova_cotacao():
    # Cobrança de Saldo
    try:
        preco_cotacao = float(request.form.get('preco_cotacao', '0'))
    except ValueError:
        preco_cotacao = 0.0

    if (current_user.balance or 0.0) < preco_cotacao:
        flash('Saldo insuficiente para solicitar esta cotação! Por favor, recarregue e tente novamente.', 'error')
        return redirect(url_for('user.dashagencia'))

    current_user.balance = (current_user.balance or 0.0) - preco_cotacao

    # Ida
    origem = request.form.get('origem')
    destino = request.form.get('destino')
    data_ida_str = request.form.get('data_ida')
    flex_ida = request.form.get('flex_ida', '0')
    mult_origem_ida = request.form.get('mult_origem_ida') if request.form.get('airport') else None
    mult_destino_ida = request.form.get('mult_destino_ida') if request.form.get('mult-dest') else None
    
    # Volta
    origem_volta = request.form.get('origem_volta')
    destino_volta = request.form.get('destino_volta')
    data_volta_str = request.form.get('data_volta')
    flex_volta = request.form.get('flex_volta', '0')
    mult_origem_volta = request.form.get('mult_origem_volta') if request.form.get('airport_volta') else None
    mult_destino_volta = request.form.get('mult_destino_volta') if request.form.get('mult-dest_volta') else None
    
    # Passageiros
    adultos = request.form.get('adultos', '1')
    criancas = request.form.get('criancas', '0')
    bebes = request.form.get('bebes', '0')
    
    classe = request.form.get('classe')
    bagagens = request.form.get('bagagens', 'Todas as opções')
    consolidadoras = ','.join(request.form.getlist('consolidadoras'))
    voos_diretos = request.form.get('voos_diretos') == 'on'
    milheiros_selecionados = request.form.getlist('milheiros')

    observacao_original = request.form.get('observacao', '').strip()
    
    # Montar bloco de detalhes extras
    detalhes_voo = []
    if flex_ida != '0': detalhes_voo.append(f"Flex. Ida: ±{flex_ida}d")
    if mult_origem_ida: detalhes_voo.append(f"Multi-Origem (Ida): {mult_origem_ida}")
    if mult_destino_ida: detalhes_voo.append(f"Multi-Destino (Ida): {mult_destino_ida}")
    
    if data_volta_str:
        if flex_volta != '0': detalhes_voo.append(f"Flex. Volta: ±{flex_volta}d")
        if origem_volta: detalhes_voo.append(f"Origem (Volta): {origem_volta}")
        if mult_origem_volta: detalhes_voo.append(f"Multi-Origem (Volta): {mult_origem_volta}")
        if destino_volta: detalhes_voo.append(f"Destino (Volta): {destino_volta}")
        if mult_destino_volta: detalhes_voo.append(f"Multi-Destino (Volta): {mult_destino_volta}")

    if voos_diretos:
        detalhes_voo.append("Filtro: Voos Diretos")
    if milheiros_selecionados:
        detalhes_voo.append(f"Milhas: {', '.join(milheiros_selecionados)}")
    
    texto_detalhes = " | ".join(detalhes_voo)
    observacao_final = f"{observacao_original}\n\n[Detalhes Adicionais: {texto_detalhes}]" if observacao_original else f"[Detalhes Adicionais: {texto_detalhes}]"

    try:
        data_ida = datetime.strptime(data_ida_str, '%Y-%m-%d').date()
        data_volta = datetime.strptime(data_volta_str, '%Y-%m-%d').date() if data_volta_str else None
        
        nova = Cotacao(
            agencia_id=current_user.id,
            origem=origem,
            destino=destino,
            data_ida=data_ida,
            data_volta=data_volta,
            adultos=int(adultos) if adultos.isdigit() else 1,
            criancas=int(criancas) if criancas.isdigit() else 0,
            bebes=int(bebes) if bebes.isdigit() else 0,
            classe=classe,
            bagagens=bagagens,
            observacao=observacao_final.strip(),
            consolidadoras=consolidadoras
        )
        db.session.add(nova)
        db.session.commit()
        flash('Cotação solicitada com sucesso!')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao solicitar cotação: {str(e)}')
        
    return redirect(url_for('user.dashagencia'))

@user_bp.route('/upload_documento', methods=['POST'])
@login_required
def upload_documento():
    if 'documento' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['documento']
    if file.filename == '':
        return jsonify({'error': 'Por favor, selecione um arquivo.'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Formato inválido. Use JPG, PNG, GIF ou PDF'}), 400
    
    filename = secure_filename(file.filename)
    timestamp = str(int(time.time()))
    unique_filename = f"{timestamp}_{filename}"
    save_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    
    file.save(save_path)

    doc = UserDocument(user_id=current_user.id, filename=filename, path=save_path)
    db.session.add(doc)
    db.session.commit()
    
    return redirect(url_for('user.dashboard'))

@user_bp.route('/download/<int:doc_id>')
@login_required
def download_document(doc_id):
    document = UserDocument.query.get_or_404(doc_id)
    if document.user_id != current_user.id:
        return "Acesso negado", 403
    return send_from_directory(UPLOAD_FOLDER, os.path.basename(document.path), as_attachment=True, download_name=document.filename)

@user_bp.route('/upload/<filename>')
@login_required
def user_documents(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@user_bp.route('/account', methods=['GET', 'POST'])
@login_required
def account():
    if request.method == 'GET':
        return render_template('settings_account.html', user=current_user)
    else:
        data = request.get_json()
        if data and 'nickname' in data:
            current_user.nick = data['nickname'][:6]
            db.session.commit()
            flash('Nickname atualizado com sucesso!')
            return jsonify({'success': True})
        return redirect(url_for('user.dashboard'))

@user_bp.route('/settings')
@login_required
def settings():
    return render_template(
        'settings.html',
        show_agencia_controls=bool(getattr(current_user, 'agencia_enabled', False)),
        is_admin=bool(getattr(current_user, 'username', None) == 'root')
    )

@user_bp.route('/settings/account')
@login_required
def account_settings():
    return render_template('settings_account.html', user=current_user)

@user_bp.route('/delete_account', methods=['POST'])
@login_required
def delete_account():
    """Deleta a conta do usuário atual (irreversível) após coletar motivo."""
    try:
        data = request.get_json(silent=True) or {}
        motivo = data.get('motivo', None)
        motivo_texto = (data.get('motivo_texto') or '').strip()

        # valida motivo
        try:
            motivo_int = int(motivo)
        except (TypeError, ValueError):
            motivo_int = None

        if motivo_int not in (1, 2, 3, 4, 5):
            return ("Motivo inválido", 400)

        if motivo_int == 5 and len(motivo_texto) == 0:
            return ("Informe sua opinião quando escolher a opção 5.", 400)

        user = current_user

        # Deleção irreversível: ORM cascade deve remover relações; documentos devem ser removidos do filesystem se existir.
        # Nota: UserDocument não está com cascade definido, então removemos explicitamente.
        try:
            user_docs = UserDocument.query.filter_by(user_id=user.id).all()
            for d in user_docs:
                try:
                    if d.path and os.path.exists(d.path):
                        os.remove(d.path)
                except Exception:
                    pass
                db.session.delete(d)
        except Exception:
            pass

        # Remove usuário
        db.session.delete(user)
        db.session.commit()

        # limpa session
        session.clear()

        # como o front envia JSON, retornamos redirect-like via status 200 e depois o JS manda para /auth/login
        return jsonify({'success': True})

    except Exception as e:
        db.session.rollback()
        return (str(e), 500)


@user_bp.route('/upload_profile_pic', methods=['POST'])
@login_required
def upload_profile_pic():

    if 'profile_pic' not in request.files:
        return jsonify({'error': 'Nenhuma imagem enviada'}), 400
    
    file = request.files['profile_pic']
    if file.filename == '':
        return jsonify({'error': 'Por favor, selecione uma imagem.'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Formato inválido. Use JPG, PNG ou GIF'}), 400
    
    filename = secure_filename(file.filename)
    timestamp = str(int(time.time()))
    unique_filename = f"{timestamp}_{filename}"
    save_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    
    file.save(save_path)

    user = current_user
    user.profile_pic = unique_filename
    db.session.commit()
    
    return render_template('settings_account.html', user=user), 200

@user_bp.route('/settings/privacy')
@login_required
def settings_privacy():
    return render_template('settingsPrivacy.html')

@user_bp.route('/settings/pagamentos')
@login_required
def pagamentos():
    cartao_salvo = CartaoSalvo.query.filter_by(user_id=current_user.id).first()
    return render_template('pagamentos.html', user=current_user, cartao_salvo=cartao_salvo)

@user_bp.route('/relatorios_agencia')
@login_required
def relatorios_agencia():
    if not getattr(current_user, 'agencia_enabled', False):
        flash('Modo agência bloqueado. Acesse o modo cotador.', 'error')
        return redirect(url_for('user.dashboard'))
    pagamentos = Payment.query.filter_by(username=current_user.username).order_by(Payment.created_at.desc()).all()
    pagamentos_formatados = []
    for p in pagamentos:
        pagamentos_formatados.append({
            'id': p.id,
            'valor': f"R$ {p.amount:.2f}",
            'data': p.created_at.strftime('%d/%m/%Y %H:%M'),
            'status': p.status,
            'description': p.description,
            'last4': p.last4
        })
        
    cotacoes = Cotacao.query.filter_by(agencia_id=current_user.id).order_by(Cotacao.created_at.desc()).all()
    cotacoes_por_mes = {}
    meses_pt = {1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril', 5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto', 9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'}
    
    for c in cotacoes:
        mes_ano = f"{meses_pt[c.created_at.month]} de {c.created_at.year}"
        if mes_ano not in cotacoes_por_mes:
            cotacoes_por_mes[mes_ano] = []
            
        cotacoes_por_mes[mes_ano].append({
            'id': c.id,
            'rota': f"{c.origem} -> {c.destino}",
            'data_ida': c.data_ida.strftime('%d/%m/%Y'),
            'status': c.status,
            'data_solicitacao': c.created_at.strftime('%d/%m/%Y %H:%M')
        })
        
    return render_template('relatorios_agencia.html', pagamentos=pagamentos_formatados, cotacoes_por_mes=cotacoes_por_mes)

@user_bp.route('/gerar_relatorio_csv')
@login_required
def gerar_relatorio_csv():
    import csv
    from flask import Response
    import io
    
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    
    # Headers
    writer.writerow(['TIPO', 'ID', 'DATA_EMISSAO', 'DESCRICAO_ROTA', 'VALOR_BASE', 'VALOR_FINAL', 'MARKUP_LUCRO', 'STATUS'])
    
    # Get Payments
    pagamentos = Payment.query.filter_by(username=current_user.username).order_by(Payment.created_at.desc()).all()
    for p in pagamentos:
        writer.writerow([
            'Pagamento',
            p.id,
            p.created_at.strftime('%d/%m/%Y %H:%M:%S'),
            p.description,
            '0.00',
            f"{p.amount:.2f}",
            '0.00',
            p.status
        ])
        
    # Get Quotes
    cotacoes = Cotacao.query.filter_by(agencia_id=current_user.id).order_by(Cotacao.created_at.desc()).all()
    for c in cotacoes:
        valor_base = 0.0
        valor_final = 0.0
        markup = 0.0
        
        if getattr(c, 'respostas', None):
            resp = c.respostas[0]
            valor_base = resp.valor_base
            valor_final = resp.valor_final
            markup = valor_final - valor_base
            
        writer.writerow([
            'Cotacao Solicitada',
            c.id,
            c.created_at.strftime('%d/%m/%Y %H:%M:%S'),
            f"{c.origem} -> {c.destino}",
            f"{valor_base:.2f}",
            f"{valor_final:.2f}",
            f"{markup:.2f}",
            c.status
        ])
        
    return Response(
        output.getvalue().encode('utf-8-sig'),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=relatorio_completo.csv"}
    )

@user_bp.route('/relatorio_cotador')
@login_required
def relatorio_cotador():
    from collections import defaultdict
    
    # Cotações Atendidas (Respondidas pelo cotador atual)
    respostas = CotacaoResposta.query.filter_by(cotador_id=current_user.id).all()
    cotacoes_atendidas_ids = [r.cotacao_id for r in respostas]
    
    # Prevenir erro de IN com lista vazia usando condição alternativa
    if cotacoes_atendidas_ids:
        cotacoes_atendidas = Cotacao.query.filter(Cotacao.id.in_(cotacoes_atendidas_ids)).all()
    else:
        cotacoes_atendidas = []
        
    atendidas_formatadas = []
    for c in cotacoes_atendidas:
        atendidas_formatadas.append({
            'id': c.id,
            'data_solicitacao': c.created_at.strftime('%d/%m/%Y'),
            'nome_cliente': c.agencia.username if c.agencia else 'Desconhecido',
            'rota': f"{c.origem} -> {c.destino}",
            'status': c.status
        })

    # Cotações Pendentes globais (não recusadas e não aceitas/respondidas por este cotador)
    ids_recusadas = [r.cotacao_id for r in CotacaoRecusada.query.filter_by(user_id=current_user.id).all()]
    query_pendentes = Cotacao.query.filter_by(status='pending')
    
    # Excluir também as que já respondi (embora geralmente percam o status pending, é bom garantir)
    ids_excluir = ids_recusadas + cotacoes_atendidas_ids
    if ids_excluir:
        query_pendentes = query_pendentes.filter(Cotacao.id.notin_(ids_excluir))
        
    cotacoes_pendentes = query_pendentes.all()

    pendentes_formatadas = []
    for c in cotacoes_pendentes:
        pendentes_formatadas.append({
            'id': c.id,
            'data_solicitacao': c.created_at.strftime('%d/%m/%Y'),
            'nome_cliente': c.agencia.username if c.agencia else 'Desconhecido',
            'rota': f"{c.origem} -> {c.destino}"
        })
        
    # Dados para Gráficos
    rendimentos_por_mes = defaultdict(float)
    comissoes_por_mes = defaultdict(float)
    meses_pt = {1: 'Jan', 2: 'Fev', 3: 'Mar', 4: 'Abr', 5: 'Mai', 6: 'Jun', 7: 'Jul', 8: 'Ago', 9: 'Set', 10: 'Out', 11: 'Nov', 12: 'Dez'}
    
    for r in respostas:
        mes_ano = f"{meses_pt[r.created_at.month]}/{r.created_at.year}"
        rendimentos_por_mes[mes_ano] += r.valor_final
        comissoes_por_mes[mes_ano] += r.comissao
        
    # Ordenar por data simplificadamente se houver vários meses
    labels_grafico_1 = list(rendimentos_por_mes.keys())
    dados_rendimentos = [round(rendimentos_por_mes[k], 2) for k in labels_grafico_1]
    dados_lucro = [round(comissoes_por_mes[k], 2) for k in labels_grafico_1]
    
    # Gráfico 2: Status (Atendidas vs Pendentes)
    labels_grafico_2 = ["Atendidas", "Pendentes"]
    dados_grafico_2 = [len(cotacoes_atendidas), len(cotacoes_pendentes)]

    return render_template('relatorio_cotador.html', 
                        cotacoes_atendidas=atendidas_formatadas, 
                        cotacoes_pendentes=pendentes_formatadas,
                        cotacoes_concluidas=atendidas_formatadas, # Simplificação: concluídas são as atendidas
                        labels_grafico_1=labels_grafico_1,
                        dados_rendimentos=dados_rendimentos,
                        dados_lucro=dados_lucro,
                        labels_grafico_2=labels_grafico_2,
                        dados_grafico_2=dados_grafico_2)

@user_bp.route('/remover_cartao_salvo', methods=['POST'])
@login_required
def remover_cartao_salvo():
    cartao = CartaoSalvo.query.filter_by(user_id=current_user.id).first()
    if cartao:
        db.session.delete(cartao)
        db.session.commit()
        flash('Cartão removido com sucesso!', 'success')
    return redirect(url_for('user.pagamentos'))

@user_bp.route('/processar_pagamento', methods=['GET', 'POST'])
@login_required
def processar_pagamento():
    cartao_existente = CartaoSalvo.query.filter_by(user_id=current_user.id).first()
    
    nome_cartao   = request.form.get('nome_cartao')
    numero_cartao = request.form.get('numero_cartao')
    validade      = request.form.get('validade')
    cvc           = request.form.get('cvc')
    cpf           = request.form.get('cpf')
    valor_str     = request.form.get('valor')
    salvar_cartao = request.form.get('salvar_cartao') == 'on'

    if not all([nome_cartao, numero_cartao, validade,
                cvc, cpf, valor_str]):
        return render_template('pagamentos.html',
                    user=current_user,
                    cartao_salvo=cartao_existente,
                    error='Preencha todos os campos')

    # valor → float (aceita vírgula ou ponto)
    try:
        valor_float = float(valor_str.replace(',', '.'))
        if valor_float <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return render_template('pagamentos.html',
                    user=current_user,
                    cartao_salvo=cartao_existente,
                    error='Valor inválido. Use número positivo.')

    # validações do cartão (tamanho, CVC, etc.) …
    numero_limpo = numero_cartao.replace(' ', '')
    if not (13 <= len(numero_limpo) <= 19):
        return render_template('pagamentos.html',
                    user=current_user,
                    cartao_salvo=cartao_existente,
                    error='Número do cartão inválido')
    if len(cvc) < 3:
        return render_template('pagamentos.html',
                    user=current_user,
                    cartao_salvo=cartao_existente,
                    error='CVC inválido')

    # simulação de gateway (substitua por Stripe, PagSeguro, etc.)
    pagamento_sucesso = True
    if not pagamento_sucesso:
        return render_template('pagamentos.html',
                user=current_user,
                cartao_salvo=cartao_existente,
                error='Falha ao processar pagamento.')

    try:
        current_user.balance = (current_user.balance or 0) + valor_float
        novo_pagamento = Payment(
            username=current_user.username,
            user_id=current_user.id,
            amount=valor_float,
            description='Recarga de saldo',
            status='completed',
            last4=numero_limpo[-4:]
        )
        db.session.add(novo_pagamento)

        if salvar_cartao:
            # Apaga cartão antigo se existir (só permitindo 1 salvo)
            cartao_antigo = CartaoSalvo.query.filter_by(user_id=current_user.id).first()
            if cartao_antigo:
                db.session.delete(cartao_antigo)
            
            # Salva o novo
            novo_cartao = CartaoSalvo(
                user_id=current_user.id,
                nome_cartao=nome_cartao,
                numero_cartao=numero_limpo,
                validade=validade,
                cpf=cpf
            )
            db.session.add(novo_cartao)

        db.session.commit()
    except Exception:
        db.session.rollback()
        return render_template('pagamentos.html',
            user=current_user,
            cartao_salvo=cartao_existente,
            error='Erro interno ao atualizar saldo.')

    flash('pagamento bem sucedido')
    return redirect(url_for('user.dashagencia'))

@user_bp.route('/settings/Milheiro')
@login_required
def settings_milheiro():
    if not getattr(current_user, 'agencia_enabled', False):
        flash('Acesso permitido apenas no modo agência.', 'error')
        return redirect(url_for('user.settings'))
    return render_template('settingsMilheiro.html')

@user_bp.route('/settings/Markup')
@login_required
def settings_markup():
    return render_template('settingsMarkup.html')

@user_bp.route('/avaliar_cotacao/<int:cotacao_id>', methods=['POST'])
@login_required
def avaliar_cotacao(cotacao_id):
    cotacao = Cotacao.query.get_or_404(cotacao_id)
    if cotacao.agencia_id != current_user.id:
        return "Acesso negado", 403
    
    rating = request.form.get('rating')
    if rating:
        val_rating = float(rating)
        cotacao.rating = val_rating
        
        # Atribuir XP ao cotador que respondeu
        # Pegamos a primeira resposta (considerando o fluxo atual)
        resposta = CotacaoResposta.query.filter_by(cotacao_id=cotacao_id).first()
        if resposta and resposta.cotador:
            if val_rating <= 2:
                xp_modificador = -5
            else:
                xp_modificador = int(val_rating)
                
            novo_xp = (resposta.cotador.xp or 0) + xp_modificador
            if novo_xp < 0:
                novo_xp = 0
                
            resposta.cotador.xp = novo_xp
            # Atualizar Level (100 XP por level)
            resposta.cotador.level = (novo_xp // 100) + 1
            
        db.session.commit()
        
        if val_rating <= 2:
            flash(f'Cotador avaliado com sucesso! O cotador perdeu {-xp_modificador} XP devido à avaliação de {int(val_rating)} estrelas.')
        else:
            flash(f'Cotador avaliado com sucesso! +{xp_modificador} XP atribuídos.')
    return redirect(url_for('user.dashagencia'))

@user_bp.route('/responder_cotacao/<int:cotacao_id>', methods=['POST'])
@login_required
def responder_cotacao(cotacao_id):
    cotacao = Cotacao.query.get_or_404(cotacao_id)
    if cotacao.status not in ('pending', 'accepted'):
        flash('Esta cotação já foi respondida ou fechada.')
        return redirect(url_for('user.dashboard'))
        
    valor_base_str = request.form.get('valor_base')
    anexos = request.files.getlist('anexos')
    
    try:
        if valor_base_str:
            valor_base = float(valor_base_str.replace(',', '.'))
        else:
            valor_base = 0.0
        # Calcular tempo de cotação (minutos)
        time_diff = datetime.utcnow() - cotacao.created_at
        tempo_minutos = int(time_diff.total_seconds() / 60)
        
        # Regra de negócio: Se o quoter tiver rating bom, aumenta comissão. Default 10%
        # Se responder rápido (em menos de 30 min), valor final cresce 5%
        # Cotação base: 
        valor_final = valor_base
        if tempo_minutos <= 30:
             valor_final *= 1.05 # Aumenta o valor por eficiência (a agência aceita pagar mais por urgencia)
        # Comissão base 10% do valor base.
        # Ajustado pela avaliação média do cotador (simulação: cotador.balance como placeholder, ou só uma % fixa por enquanto)
        comissao = valor_base * 0.10
        # Se o cotador for bem avaliado no passado, poderia dar +2% etc.
        
        resposta = CotacaoResposta(
            cotacao_id=cotacao.id,
            cotador_id=current_user.id,
            tempo_cotacao_minutos=tempo_minutos,
            valor_base=valor_base,
            valor_final=valor_final,
            comissao=comissao
        )
        db.session.add(resposta)
        
        # Salvar anexos
        from models.user import CotacaoAnexo
        for file in anexos:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = str(int(time.time()))
                unique_filename = f"quote_{timestamp}_{filename}"
                save_path = os.path.join(UPLOAD_FOLDER, unique_filename)
                file.save(save_path)
                
                anexo = CotacaoAnexo(resposta=resposta, filename=filename, path=save_path)
                db.session.add(anexo)
                
        cotacao.status = 'answered'
        db.session.commit()
        
        aceitas = session.get('accepted_quotes', [])
        if cotacao_id in aceitas:
            aceitas.remove(cotacao_id)
            session['accepted_quotes'] = aceitas
            session.modified = True
            
        flash('Resposta enviada com sucesso!')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao despachar cotação: {str(e)}')
        
    return redirect(url_for('user.dashboard'))

@user_bp.route('/exportar_cotacao_pdf/<int:cotacao_id>', methods=['GET'])
@login_required
def exportar_cotacao_pdf(cotacao_id):
    cotacao = Cotacao.query.get_or_404(cotacao_id)
    if cotacao.agencia_id != current_user.id:
        flash('Acesso negado: você só pode exportar suas próprias cotações.', 'error')
        return redirect(url_for('user.dashagencia'))
        
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Cabeçalho
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, f"Relatorio de Cotacao #{cotacao.id} - CotaGO", ln=True, align='C')
    pdf.ln(10)
    
    # Detalhes Fixos
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, "Detalhes do Pedido:", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, f"Origem: {cotacao.origem} -> Destino: {cotacao.destino}", ln=True)
    pdf.cell(200, 10, f"Data Ida: {cotacao.data_ida.strftime('%d/%m/%Y')}", ln=True)
    if cotacao.data_volta:
        pdf.cell(200, 10, f"Data Volta: {cotacao.data_volta.strftime('%d/%m/%Y')}", ln=True)
    pdf.cell(200, 10, f"Passageiros: {cotacao.passageiros}", ln=True)
    pdf.cell(200, 10, f"Classe: {cotacao.classe}", ln=True)
    if getattr(cotacao, 'consolidadoras', None):
        pdf.cell(200, 10, f"Preferencia: {cotacao.consolidadoras}", ln=True)
    if getattr(cotacao, 'observacao', None):
    # Limpa eventuais caracteres que desarmen latin-1 de forma agressiva
        obs = cotacao.observacao.encode('latin-1', 'replace').decode('latin-1')
        pdf.cell(200, 10, "Observacao da Agencia e Detalhes Adicionais:", ln=True)
        pdf.multi_cell(0, 8, obs)
    
    pdf.ln(10)
    
    # Respostas
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, "Recebimentos Comerciais:", ln=True)
    pdf.set_font("Arial", size=12)
    
    if cotacao.respostas:
        for resp in cotacao.respostas:
            pdf.cell(200, 10, f"- Respondido pelo Cotador: {resp.cotador.username}", ln=True)
            pdf.cell(200, 10, f"  Tempo de resposta: {resp.tempo_cotacao_minutos} minutos", ln=True)
            pdf.cell(200, 10, f"  Precificacao Final: R$ {resp.valor_final:.2f}", ln=True)
            pdf.cell(200, 10, f"  Comissao do cotador: R$ {resp.comissao:.2f}", ln=True)
            pdf.ln(5)
    else:
        pdf.cell(200, 10, "Nenhuma resposta comercial recebida para relatorio.", ln=True)
        
    # Grava e despacha pela memória
    try:
        pdf_bytes = pdf.output(dest='S').encode('latin-1')
    except TypeError:
        # fpdf2 compatibility
        pdf_bytes = pdf.output()
        
    buffer = io.BytesIO(pdf_bytes)
    return send_file(buffer, as_attachment=True, download_name=f'documento_cotacao_{cotacao.id}.pdf', mimetype='application/pdf')

# ==========================================
# Radar API (Tempo Real)
# ==========================================
@user_bp.route('/api/novas_cotacoes')
@login_required
def novas_cotacoes():
    # Retorna IDs das cotações pendentes, excluindo as que o usuário recusou
    ids_recusadas = [r.cotacao_id for r in CotacaoRecusada.query.filter_by(user_id=current_user.id).all()]
    if ids_recusadas:
        pending_quotes = Cotacao.query.filter_by(status='pending').filter(Cotacao.id.notin_(ids_recusadas)).all()
    else:
        pending_quotes = Cotacao.query.filter_by(status='pending').all()
    lista_ids = [c.id for c in pending_quotes]
    return jsonify({'ids': lista_ids})

# ==========================================
# Aceitar / Recusar Cotação (SPA)
# ==========================================
@user_bp.route('/aceitar_cotacao/<int:cotacao_id>', methods=['POST'])
@login_required
def aceitar_cotacao(cotacao_id):
    """Accept a quote: changes status to 'accepted' globally.
    The quote disappears from ALL users' inboxes via the SPA radar."""
    cotacao = Cotacao.query.get_or_404(cotacao_id)
    if cotacao.status != 'pending':
        return jsonify({'success': False, 'msg': 'Esta cotação já foi aceita ou respondida.'}), 409
    
    try:
        cotacao.status = 'accepted'
        db.session.commit()
        
        aceitas = session.get('accepted_quotes', [])
        if cotacao_id not in aceitas:
            aceitas.append(cotacao_id)
        session['accepted_quotes'] = aceitas
        session.modified = True
        
        return jsonify({'success': True, 'msg': 'Cotação aceita com sucesso!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'msg': str(e)}), 500

@user_bp.route('/recusar_cotacao/<int:cotacao_id>', methods=['POST'])
@login_required
def recusar_cotacao(cotacao_id):
    """Refuse a quote: hides it only for the current user.
    Other users will still see the quote in their inboxes."""
    cotacao = Cotacao.query.get(cotacao_id)
    if not cotacao:
        return jsonify({'success': False, 'msg': 'Cotação não encontrada.'}), 404
    
    # Check if already refused
    ja_recusou = CotacaoRecusada.query.filter_by(user_id=current_user.id, cotacao_id=cotacao_id).first()
    if ja_recusou:
        return jsonify({'success': True, 'msg': 'Cotação já recusada anteriormente.'})
    
    try:
        recusa = CotacaoRecusada(user_id=current_user.id, cotacao_id=cotacao_id)
        db.session.add(recusa)
        db.session.commit()
        return jsonify({'success': True, 'msg': 'Cotação recusada com sucesso.'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'msg': str(e)}), 500

@user_bp.route('/cancelar_cotacao_aceita/<int:cotacao_id>', methods=['POST'])
@login_required
def cancelar_cotacao_aceita(cotacao_id):
    """Cancel a previously accepted quote. Reverts status to 'pending'
    so other quoters can pick it up. The agency sees it was cancelled."""
    cotacao = Cotacao.query.get_or_404(cotacao_id)
    if cotacao.status != 'accepted':
        return jsonify({'success': False, 'msg': 'Esta cotação não está em estado aceito.'}), 409
    
    try:
        cotacao.status = 'pending'
        
        # Penalidade de XP por desistir da cotação
        if current_user.xp > 0:
            current_user.xp -= 1
            current_user.level = (current_user.xp // 100) + 1
            
        db.session.commit()
        
        aceitas = session.get('accepted_quotes', [])
        if cotacao_id in aceitas:
            aceitas.remove(cotacao_id)
            session['accepted_quotes'] = aceitas
            session.modified = True
            
        return jsonify({
            'success': True, 
            'msg': 'Cotação devolvida. Você perdeu 1 de XP.',
            'new_xp': current_user.xp,
            'new_level': current_user.level
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'msg': str(e)}), 500
    
    
@user_bp.route('/api/ticket-diario/resgatar', methods=['POST'])
@login_required
def resgatar_ticket_diario():
    """
    Resgata o ticket diário e aplica XP imediatamente no usuário logado.
    Também entrega bônus semanal ao completar os 7 tickets.
    """
    try:
        today = datetime.utcnow().date()
        week_start = today - timedelta(days=today.weekday())  # segunda-feira da semana atual

        # Reset semanal automático quando muda a semana
        if current_user.weekly_ticket_week_start != week_start:
            current_user.weekly_ticket_week_start = week_start
            current_user.weekly_ticket_progress = 0
            current_user.weekly_ticket_bonus_claimed = False
            current_user.weekly_ticket_last_claim_date = None

        # Evita múltiplos resgates no mesmo dia
        if current_user.weekly_ticket_last_claim_date == today:
            return jsonify({
                'success': False,
                'msg': 'Ticket diário já foi resgatado hoje.',
                'already_claimed_today': True,
                'xp': current_user.xp or 0,
                'level': current_user.level or 1,
                'weekly_progress': current_user.weekly_ticket_progress or 0,
                'weekly_bonus_awarded': False
            }), 409

        # XP por dia (1..7)
        daily_xp_table = {
            1: 5,
            2: 5,
            3: 5,
            4: 5,
            5: 5,
            6: 10,
            7: 20
        }

        next_day = (current_user.weekly_ticket_progress or 0) + 1
        if next_day > 7:
            # Segurança extra
            next_day = 7

        daily_xp = daily_xp_table.get(next_day, 5)
        bonus_xp = 0
        weekly_bonus_awarded = False

        # Aplica XP diário imediatamente
        current_user.weekly_ticket_progress = next_day
        current_user.weekly_ticket_last_claim_date = today
        current_user.xp = (current_user.xp or 0) + daily_xp

        # Bônus por concluir a semana
        if current_user.weekly_ticket_progress >= 7 and not current_user.weekly_ticket_bonus_claimed:
            bonus_xp = 30
            current_user.xp += bonus_xp
            current_user.weekly_ticket_bonus_claimed = True
            weekly_bonus_awarded = True

        # Recalcula nível (100 XP por nível)
        current_user.level = (current_user.xp // 100) + 1

        db.session.commit()

        return jsonify({
            'success': True,
            'msg': f'Ticket diário resgatado! +{daily_xp} XP',
            'daily_xp': daily_xp,
            'bonus_xp': bonus_xp,
            'weekly_bonus_awarded': weekly_bonus_awarded,
            'xp': current_user.xp,
            'level': current_user.level,
            'weekly_progress': current_user.weekly_ticket_progress,
            'week_start': week_start.isoformat(),
            'claimed_date': today.isoformat()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'msg': str(e)}), 500


@user_bp.route('/settingsDFA')
@login_required
def settingsDFA():
    if not getattr(current_user, 'agencia_enabled', False):
        flash('Acesso permitido apenas no modo agência.', 'error')
        return redirect(url_for('user.settings'))
    flash('Acesso adm para configurações de funcionário.')
    return render_template('settingsDFA.html', user=current_user)
    
    
##################################################################################
# route secret                                                                ####
##################################################################################
@user_bp.route('/admSecret')
@login_required
def admSecret():
    # Somente admin: username=root e senha= CotaGO@2adm
    # (a senha é comparada com o hash salvo no banco)
    if (
        getattr(current_user, 'username', None) == 'root'
        and check_password_hash(getattr(current_user, 'password', ''), 'CotaGO@2adm')
    ):
        return render_template('dashadm.html', user=current_user)

    flash('Acesso negado: rota administrativa.', 'error')
    return redirect(url_for('index'))

@user_bp.route('/api/usuarios', methods=['GET'])
@login_required
def api_usuarios():
    """Lista todos os usuários (exceto root)"""
    if (
        getattr(current_user, 'username', None) != 'root'
        or not check_password_hash(getattr(current_user, 'password', ''), 'CotaGO@2adm')
    ):
        return jsonify({'success': False, 'msg': 'Acesso negado'}), 403
    
    usuarios = Usuario.query.filter(Usuario.username != 'root').order_by(Usuario.username).all()
    usuarios_data = []
    
    for u in usuarios:
        usuarios_data.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'cpf': u.cpf,
            'agencia_enabled': u.agencia_enabled,
            'xp': u.xp,
            'level': u.level
        })
    
    return jsonify({'success': True, 'usuarios': usuarios_data})

@user_bp.route('/api/toggle-agencia', methods=['POST'])
@login_required
def api_toggle_agencia():
    """Alterna permissão de modo agência para um usuário"""
    if (
        getattr(current_user, 'username', None) != 'root'
        or not check_password_hash(getattr(current_user, 'password', ''), 'CotaGO@2adm')
    ):
        return jsonify({'success': False, 'msg': 'Acesso negado'}), 403
    
    data = request.get_json()
    usuario_id = data.get('usuario_id')
    
    if not usuario_id:
        return jsonify({'success': False, 'msg': 'ID do usuário não fornecido'}), 400
    
    usuario = Usuario.query.get(usuario_id)
    if not usuario or usuario.username == 'root':
        return jsonify({'success': False, 'msg': 'Usuário não encontrado'}), 404
    
    try:
        usuario.agencia_enabled = not usuario.agencia_enabled
        db.session.commit()
        
        return jsonify({
            'success': True,
            'msg': f"Modo agência {'liberado' if usuario.agencia_enabled else 'bloqueado'} para {usuario.username}",
            'agencia_enabled': usuario.agencia_enabled,
            'usuario_id': usuario.id
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'msg': str(e)}), 500

# route secret
