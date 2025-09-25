from flask import Flask, render_template, request, redirect, url_for, session, send_file
import random
from gtts import gTTS

app = Flask(__name__)
app.secret_key = "faithflow_secret"

# ---------------- DADOS ----------------
versiculos = [
    "Filipenses 4:13 - Posso todas as coisas naquele que me fortalece.",
    "Jeremias 29:11 - Porque eu bem sei os planos que tenho para vós.",
    "Salmos 23:1 - O Senhor é meu pastor; nada me faltará.",
    "Mateus 6:33 - Buscai primeiro o Reino de Deus."
]

desafios = [
    "Ore por 2 minutos e ganhe uma estrela de fé!",
    "Compartilhe uma palavra de encorajamento com alguém hoje.",
    "Leia um capítulo da Bíblia e reflita sobre ele.",
    "Envie uma oração anônima no chat da comunidade."
]

chat_posts = []
impacto = 0
user_estrelas = {}

# Dicionário simples para login/usuários
usuarios = {}  # chave=username, valor=senha


# ---------------- ROTAS ----------------

@app.route('/')
def home():
    if 'user' not in session:
        session['user'] = f"Usuário{random.randint(1000,9999)}"
    user = session['user']
    if user not in user_estrelas:
        user_estrelas[user] = 0

    versiculo = random.choice(versiculos)
    desafio = random.choice(desafios)
    estrelas = user_estrelas[user]

    # Passando a lista completa de versículos
    return render_template(
        'home.html',
        versiculo=versiculo,
        desafio=desafio,
        estrelas=estrelas,
        user=user,
        versiculos=versiculos  # <-- IMPORTANTE
    )

# --------- LOGIN / CADASTRO ---------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        senha = request.form.get('senha')

        if usuario in usuarios and usuarios[usuario] == senha:
            session['user'] = usuario
            return redirect(url_for('home'))
        else:
            erro = "Usuário ou senha incorretos."
            return render_template('login.html', erro=erro)

    return render_template('login.html', erro=None)

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        senha = request.form.get('senha')

        if usuario in usuarios:
            erro = "Usuário já existe."
            return render_template('cadastro.html', erro=erro)
        else:
            usuarios[usuario] = senha
            session['user'] = usuario
            return redirect(url_for('home'))

    return render_template('cadastro.html', erro=None)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# --------- VERSÍCULO / ÁUDIO ---------

@app.route('/audio_versiculo/<int:index>')
def audio_versiculo_index(index):
    versiculo = versiculos[index % len(versiculos)]
    tts = gTTS(versiculo, lang='pt-br')
    filename = "static/versiculo.mp3"
    tts.save(filename)
    return send_file(filename, as_attachment=False)

# --------- PERFIL / PLANO DE FÉ ---------

@app.route('/perfil', methods=['GET', 'POST'])
def perfil():
    if 'user' not in session:
        return redirect(url_for('login'))

    pesquisa_url = None
    resposta_ia = None

    if request.method == 'POST':
        foco = request.form.get('desafio', '').strip()
        if foco:
            versiculo_sugerido = random.choice(versiculos)
            desafios_relacionados = [
                f"Ore por 5 minutos focando em {foco}.",
                f"Leia um capítulo da Bíblia e medite sobre {foco}.",
                f"Compartilhe uma palavra de encorajamento relacionada a {foco}."
            ]
            resposta_ia = f"Plano de hoje: {random.choice(desafios_relacionados)}\nVersículo sugerido: {versiculo_sugerido}"

            termo = foco.replace(" ", "+")
            pesquisa_url = f"https://www.bible.com/pt/search?q={termo}"

    return render_template('perfil.html', resposta_ia=resposta_ia, pesquisa_url=pesquisa_url)

# --------- OUTRAS ROTAS ---------

@app.route('/orei', methods=['POST'])
def orei():
    user = session['user']
    user_estrelas[user] += 1
    return redirect(url_for('home'))

@app.route('/comunidade', methods=['GET', 'POST'])
def comunidade():
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        nome = request.form.get('nome', session.get('user', 'Anônimo'))
        mensagem = request.form.get('mensagem')
        if mensagem:
            chat_posts.append({'nome': nome, 'mensagem': mensagem})
        return redirect(url_for('comunidade'))

    return render_template('comunidade.html', chat_posts=chat_posts[-10:])

@app.route('/doacoes', methods=['GET', 'POST'])
def doacoes():
    if 'user' not in session:
        return redirect(url_for('login'))

    global impacto
    if request.method == 'POST':
        valor = float(request.form.get('valor', 0))
        impacto += valor
        return redirect(url_for('doacoes'))

    largura_impacto = impacto if impacto <= 100 else 100
    return render_template('doacoes.html', impacto=impacto, largura_impacto=largura_impacto)

@app.route('/leaderboard')
def leaderboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    ranking = sorted(user_estrelas.items(), key=lambda x: x[1], reverse=True)
    return render_template('leaderboard.html', ranking=ranking)

@app.route('/youtube')
def youtube():
    if 'user' not in session:
        return redirect(url_for('login'))

    canal_url = "https://www.youtube.com/embed?listType=playlist&list=SEU_PLAYLIST_ID"
    return render_template('youtube.html', canal_url=canal_url)


# ---------------- EXECUÇÃO ----------------
if __name__ == '__main__':
    app.run(debug=True)
