"""Apresentacao 16:9; usa as capturas locais e incorpora as imagens no PDF."""

from math import atan2, cos, sin, pi
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


WIDTH, HEIGHT = 960, 540
NAVY = '#111f36'
INK = '#172740'
MUTED = '#52647c'
BLUE = '#2563eb'
LIGHT = '#f2f5fa'
LINE = '#dce4ef'
GREEN = '#137c65'
FONT, BOLD, MONO = 'Helvetica', 'Helvetica-Bold', 'Courier'


def build_presentation(root: Path):
    global FONT, BOLD, MONO
    fonts = Path('C:/Windows/Fonts')
    if all((fonts / name).exists() for name in ['segoeui.ttf', 'segoeuib.ttf', 'consola.ttf']):
        for name, file in [('SlideText', 'segoeui.ttf'), ('SlideBold', 'segoeuib.ttf'), ('SlideCode', 'consola.ttf')]:
            pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
        FONT, BOLD, MONO = 'SlideText', 'SlideBold', 'SlideCode'
    output = root / 'apresentacao.pdf'
    pdf = canvas.Canvas(str(output), pagesize=(WIDTH, HEIGHT), pageCompression=1)
    pdf.setTitle('StockFlow | Sistema de Controle de Estoque')
    pdf.setSubject('Apresentação do projeto Tkinter, MySQL e Matplotlib — 20 minutos')
    number = 0

    def rect(x, y, w, h, fill, stroke=None, radius=12):
        pdf.setFillColor(colors.HexColor(fill))
        pdf.setStrokeColor(colors.HexColor(stroke or fill))
        pdf.roundRect(x, y, w, h, radius, fill=1, stroke=bool(stroke))

    def text(value, x, y, size=16, color=INK, bold=False):
        pdf.setFont(BOLD if bold else FONT, size)
        pdf.setFillColor(colors.HexColor(color))
        pdf.drawString(x, y, value)

    def paragraph(value, x, top, w, size=17, color=MUTED, bold=False):
        style = ParagraphStyle('slide', fontName=BOLD if bold else FONT, fontSize=size,
                               leading=size * 1.36, textColor=colors.HexColor(color))
        item = Paragraph(value, style)
        _, h = item.wrap(w, HEIGHT)
        if top - h < 40:
            raise ValueError(f'Texto excede o slide {number}: {value[:60]}')
        item.drawOn(pdf, x, top - h)
        return top - h

    def arrow(x0, y0, x1, y1, color=BLUE):
        pdf.setStrokeColor(colors.HexColor(color))
        pdf.setLineWidth(1.6)
        pdf.line(x0, y0, x1, y1)
        angle = atan2(y1 - y0, x1 - x0)
        for delta in (-pi / 6, pi / 6):
            pdf.line(x1, y1, x1 - 8 * cos(angle + delta), y1 - 8 * sin(angle + delta))

    def start(title, subtitle, section='O PROJETO', dark=False):
        nonlocal number
        number += 1
        pdf.setFillColor(colors.HexColor(NAVY if dark else LIGHT))
        pdf.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
        pdf.setFillColor(colors.HexColor(BLUE))
        pdf.rect(0, HEIGHT - 6, WIDTH, 6, fill=1, stroke=0)
        text(f'STOCKFLOW  /  {section}', 48, 501, 10, '#a8bada' if dark else BLUE, True)
        if title:
            text(title, 48, 452, 31, '#ffffff' if dark else INK, True)
            paragraph(subtitle, 48, 434, 860, 14, '#bac9dd' if dark else MUTED)
        text('Python + Tkinter + MySQL', 48, 20, 10, '#a8bada' if dark else MUTED)
        text(f'{number:02d} / 17', 863, 20, 10, '#a8bada' if dark else MUTED)

    def end():
        pdf.showPage()

    def card(x, y, w, h, tag, title, body):
        rect(x, y, w, h, '#ffffff', LINE)
        compact = h <= 160
        text(tag, x + 20, y + h - (23 if compact else 31), 10 if compact else 12, BLUE, True)
        bottom = paragraph(title, x + 20, y + h - (37 if compact else 49),
                           w - 40, 18 if compact else 21, INK, True)
        bottom = paragraph(body, x + 20, bottom - 13, w - 40, 14 if compact else 16)
        if bottom < y + 10:
            raise ValueError(f'Conteudo excede o cartao do slide {number}: {title}')

    def shot(name, x, y, w, h, note=True, focus=None):
        path = root / 'docs' / 'imagens' / name
        if not path.exists():
            raise FileNotFoundError(f'Captura ausente: {path}; execute docs/capturar_telas.py.')
        reader = ImageReader(str(path))
        iw, ih = reader.getSize()
        # O recorte e uma janela vetorial no PDF; a captura original e preservada.
        left, top, right, bottom = focus or (0, 0, iw, ih)
        scale = min(w / (right - left), h / (bottom - top))
        dw, dh = (right - left) * scale, (bottom - top) * scale
        px, py = x + (w - dw) / 2, y + (h - dh) / 2
        rect(px - 5, py - 5, dw + 10, dh + 10, '#ffffff', LINE, 7)
        pdf.saveState()
        clip = pdf.beginPath()
        clip.rect(px, py, dw, dh)
        pdf.clipPath(clip, stroke=0, fill=0)
        pdf.drawImage(reader, px - left * scale, py - (ih - bottom) * scale,
                      iw * scale, ih * scale, mask='auto')
        pdf.restoreState()
        if note:
            text('Captura da interface • dados fictícios em memória', x, y - 21, 10, MUTED)

    def code_block(lines, x, y, w, h, size=16):
        rect(x, y, w, h, NAVY)
        pdf.setFont(MONO, size)
        pdf.setFillColor(colors.HexColor('#e0eaff'))
        for index, line in enumerate(lines):
            pdf.drawString(x + 20, y + h - 33 - index * (size * 1.5), line)

    # 01 — Capa
    start('', '', 'APRESENTAÇÃO DO PROJETO', dark=True)
    text('STOCKFLOW', 48, 380, 43, '#ffffff', True)
    paragraph('Controle de estoque<br/>com histórico e indicadores', 48, 351, 363, 25, '#ffffff')
    paragraph('Aplicação desktop desenvolvida em Python, com Tkinter e banco de dados MySQL.',
              48, 247, 345, 18, '#bac9dd')
    for x, label in [(48, 'TKINTER'), (146, 'MYSQL'), (237, 'MATPLOTLIB')]:
        rect(x, 126, 88 if label != 'MATPLOTLIB' else 125, 29, '#233857', radius=6)
        text(label, x + 11, 135, 10, '#e0eaff', True)
    paragraph('Antonio • Artur C • Eduardo<br/>Trabalho T2 · apresentação de 20 minutos',
              48, 97, 390, 12, '#bac9dd')
    shot('02_dashboard.png', 432, 115, 480, 312, note=False)
    text('Interface do projeto com dados de demonstração', 440, 87, 10, '#bac9dd')
    end()

    # 02 — Problema
    start('Qual problema queremos resolver?', 'Manter o saldo atual e entender o que aconteceu com cada produto.')
    card(48, 127, 276, 246, '01 / SALDO', 'Quanto temos?',
         'Consultar a quantidade disponível e identificar produtos abaixo do estoque mínimo.')
    card(342, 127, 276, 246, '02 / HISTÓRICO', 'O que mudou?',
         'Acompanhar entradas e saídas geradas durante o cadastro, a edição e a exclusão.')
    card(636, 127, 276, 246, '03 / VISÃO GERAL', 'Como acompanhar?',
         'Reunir indicadores e gráficos para facilitar a leitura dos dados do estoque.')
    text('Objetivo: centralizar produtos, movimentações e consultas em uma aplicação desktop.', 48, 76, 16, INK, True)
    end()

    # 03 — Escopo
    start('Da autenticação à visão do estoque', 'Uma conta acessa seus próprios produtos e movimentações.')
    for index, (label, body) in enumerate([
        ('Entrar', 'Login ou criação de conta.'), ('Gerenciar', 'Consultar, cadastrar, editar e excluir.'),
        ('Movimentar', 'Adicionar ou retirar unidades.'), ('Analisar', 'Ver histórico, indicadores e gráficos.'),
    ]):
        x = 48 + index * 222
        rect(x, 231, 198, 137, '#ffffff', LINE)
        text(f'0{index + 1}', x + 16, 338, 13, BLUE, True)
        text(label, x + 16, 306, 21, INK, True)
        paragraph(body, x + 16, 287, 165, 15)
        if index < 3:
            arrow(x + 201, 301, x + 218, 301)
    paragraph('Escopo escolhido: controle de estoque', 48, 176, 820, 22, INK, True)
    paragraph('O CRUD principal é o de produtos. As movimentações são registradas automaticamente; '
              'a tela de histórico permite consultar os registros.', 48, 136, 820, 18)
    end()

    # 04 — Tecnologias
    start('Tecnologias e responsabilidades', 'A interface, a persistência e a visualização têm funções distintas.', 'IMPLEMENTAÇÃO')
    for x, title, desc in [(48, 'Python + Tkinter', 'Janelas, formulários e navegação.'),
                           (342, 'MySQL + Connector', 'Consultas, relações e persistência.'),
                           (636, 'Matplotlib', 'Gráficos dentro da janela principal.')]:
        card(x, 180, 276, 193, 'TECNOLOGIA', title, desc)
    rect(48, 67, 864, 81, NAVY)
    paragraph('Apoio ao projeto', 67, 130, 250, 17, '#ffffff', True)
    paragraph('logging: arquivo de erros  •  hashlib: senhas com PBKDF2<br/>'
              'ReportLab: documentação e slides em PDF', 330, 129, 554, 16, '#e0eaff')
    end()

    # 05 — Login
    start('Login e cadastro de contas', 'A sessão identifica o proprietário dos dados.', 'INTERFACE')
    paragraph('Acesso ao sistema', 48, 365, 290, 23, INK, True)
    paragraph('Usuário e senha são obrigatórios.<br/><br/>Novas contas começam com estoque vazio.<br/><br/>'
              'Senhas novas usam PBKDF2 e salt aleatório.', 48, 316, 282, 18)
    shot('01_login.png', 366, 108, 546, 300, focus=(390, 120, 710, 580))
    paragraph('Login inicial: admin / admin123. “Sair da conta” retorna à tela de login.', 48, 76, 850, 15)
    end()

    # 06 — Consulta
    start('Produtos: consulta e ações do CRUD', 'Uma tabela reúne os dados usados nas operações do dia a dia.', 'INTERFACE')
    paragraph('Dados do produto', 48, 365, 240, 22, INK, True)
    paragraph('Nome e categoria<br/>Quantidade<br/>Preço unitário<br/>Estoque mínimo', 48, 321, 224, 18)
    paragraph('Alerta visual', 48, 201, 224, 21, INK, True)
    paragraph('O mouse aparece em destaque: 4 unidades para um mínimo de 5.', 48, 165, 224, 16)
    shot('03_produtos.png', 302, 101, 610, 303, focus=(0, 0, 1200, 540))
    end()

    # 07 — Formulários
    start('Cadastrar e editar: um exemplo completo', 'O mesmo formulário atende à criação e à alteração de produtos.', 'CRUD')
    text('CREATE / quantidade inicial', 58, 375, 14, BLUE, True)
    shot('04_cadastro.png', 48, 111, 270, 248, note=False)
    text('UPDATE / novo saldo total', 362, 375, 14, BLUE, True)
    shot('06_edicao.png', 352, 111, 270, 248, note=False)
    rect(659, 95, 253, 260, NAVY)
    text('10 → 15', 680, 297, 37, '#ffffff', True)
    paragraph('A quantidade aumenta em 5 unidades.', 680, 258, 211, 18, '#e0eaff')
    paragraph('O histórico recebe ENTRADA 5, e não uma nova entrada de 15.', 680, 194, 211, 16, '#e0eaff')
    text('Capturas da interface com dados fictícios em memória.', 48, 64, 11, MUTED)
    end()

    # 08 — Histórico
    start('O histórico acompanha o ciclo do produto', 'A exclusão preserva as movimentações já registradas.', 'REGRAS DO ESTOQUE')
    paragraph('Webcam USB', 48, 367, 268, 23, INK, True)
    for y, heading, body in [(310, '+10 no cadastro', 'Saldo: 10 unidades.'),
                              (233, '+5 na edição', 'Novo saldo: 15 unidades.'),
                              (156, '−15 na exclusão', 'Produto removido; histórico mantido.')]:
        text(heading, 48, y, 21, BLUE, True)
        paragraph(body, 48, y - 14, 258, 15)
    shot('09_historico.png', 340, 107, 572, 293, focus=(0, 0, 1200, 540))
    end()

    # 09 — Dashboard
    start('Dashboard: indicadores e três gráficos', 'As consultas consideram os dados da conta autenticada.', 'VISUALIZAÇÃO')
    shot('02_dashboard.png', 48, 103, 560, 294)
    for y, heading, body in [(363, 'Estoque atual', 'Quantidade disponível por produto.'),
                              (271, 'Entradas × saídas', 'Comparação das movimentações.'),
                              (179, 'Valor bruto das saídas', 'Quantidade × preço histórico das saídas pelo ajuste negativo.')]:
        text(heading, 646, y, 19, INK, True)
        paragraph(body, 646, y - 16, 266, 16)
    paragraph('O terceiro gráfico não representa lucro. Edições, exclusões e registros sem preço histórico não entram no valor bruto.',
              48, 65, 862, 12)
    end()

    # 10 — Modelo relacional
    start('MySQL: como os dados se relacionam', 'Três tabelas conectam a conta, o saldo atual e o histórico.', 'BANCO DE DADOS')
    def entity(x, title, fields):
        rect(x, 129, 254, 243, '#ffffff', LINE)
        rect(x, 325, 254, 47, NAVY, radius=8)
        text(title, x + 18, 340, 20, '#ffffff', True)
        for i, field in enumerate(fields):
            text(field, x + 18, 299 - i * 23, 14, INK)
    entity(48, 'usuarios', ['PK  id', 'usuario  [único]', 'senha  [hash]'])
    entity(353, 'produtos', ['PK  id', 'FK  usuario_id', 'nome / categoria', 'quantidade / preço', 'estoque_minimo', 'Único: usuario_id + nome'])
    entity(658, 'movimentacoes', ['PK  id', 'FK  usuario_id / produto_id', 'produto_nome / tipo', 'quantidade', 'preco_unitario  [opcional]', 'data_hora'])
    arrow(305, 281, 349, 281)
    text('1 : N', 312, 293, 10, BLUE, True)
    arrow(610, 281, 654, 281)
    text('1 : N', 617, 293, 10, BLUE, True)
    paragraph('usuarios também se relaciona com movimentacoes (1:N). Ao excluir um produto, '
              'produto_id recebe NULL; produto_nome preserva a identificação no histórico.', 48, 100, 860, 15)
    end()

    # 11 — UML
    start('POO: classes com responsabilidades definidas', 'Diagrama simplificado de dependências; main.py coordena a inicialização.', 'ARQUITETURA')
    def uml(x, y, title, lines):
        rect(x, y, 365, 135, '#ffffff', LINE)
        text(title, x + 18, y + 105, 20, BLUE, True)
        pdf.setStrokeColor(colors.HexColor(LINE))
        pdf.line(x + 16, y + 90, x + 349, y + 90)
        for i, line in enumerate(lines):
            text(line, x + 18, y + 65 - i * 23, 14)
    uml(48, 248, 'LoginWindow', ['+ login() / open_registration()', '− database / on_success'])
    uml(547, 248, 'MainWindow', ['+ show_products() / show_dashboard()', '− database / on_logout'])
    uml(48, 65, 'DatabaseManager', ['+ connect() / initialize_database()', '+ CRUD / list_movements() / dashboard_stats()'])
    uml(547, 65, 'Logger', ['+ configurar()', '+ registrar(error)'])
    arrow(220, 244, 220, 204)
    text('consulta', 234, 221, 11, BLUE)
    arrow(730, 244, 730, 204)
    text('registra erros', 744, 221, 11, BLUE)
    arrow(541, 280, 419, 181)
    text('CRUD', 462, 237, 11, BLUE)
    paragraph('LoginWindow também usa Logger. + métodos públicos · − atributos internos à classe.', 48, 56, 850, 10)
    end()

    # 12 — Transações
    start('CRUD com transação e filtro por usuário', 'Exemplo: editar a quantidade de um produto e registrar a diferença.', 'IMPLEMENTAÇÃO')
    for index, title in enumerate(['Ler e bloquear', 'Atualizar saldo', 'Gravar movimento', 'Confirmar']):
        x = 48 + index * 222
        rect(x, 282, 198, 83, '#ffffff', LINE)
        text(f'0{index + 1}', x + 14, 338, 11, BLUE, True)
        paragraph(title, x + 14, 322, 175, 17, INK, True)
        if index < 3:
            arrow(x + 201, 322, x + 218, 322)
    code_block(['SELECT nome, quantidade FROM produtos',
                'WHERE id = %s AND usuario_id = %s FOR UPDATE'], 48, 156, 864, 95, 19)
    paragraph('Parâmetros SQL', 48, 122, 260, 18, INK, True)
    paragraph('Valores são passados separadamente à consulta; usuario_id restringe o acesso à conta ativa.', 48, 94, 480, 15)
    paragraph('Tratamento da transação', 595, 122, 317, 18, INK, True)
    paragraph('Sucesso: commit().<br/>Falha antes do commit: rollback().', 595, 94, 317, 15)
    end()

    # 13 — Validação
    start('Validações e regras de entrada', 'Mensagens orientam o usuário antes de concluir as operações.', 'QUALIDADE')
    card(48, 225, 420, 155, 'CAMPOS', 'Dados obrigatórios e numéricos', 'Nome, categoria, quantidade, preço e mínimo; sem valores negativos no formulário.')
    card(492, 225, 420, 155, 'DUPLICIDADE', 'Um nome por conta', 'Nomes e categorias são normalizados: minúsculas, sem acentos e espaços duplicados.')
    card(48, 55, 420, 155, 'SALDO', 'Retirada limitada ao estoque', 'No ajuste rápido, positivo adiciona e negativo retira. Zero e saída maior que o saldo são recusados.')
    card(492, 55, 420, 155, 'CONTAS', 'Cadastro de usuário validado', 'Usuário único, senha com 8 ou mais caracteres e confirmação de senha correspondente.')
    end()

    # 14 — Log e evidências
    start('Log de erros e situação da verificação', 'Falhas tratadas são registradas em error.log com data, hora e traceback.', 'QUALIDADE')
    code_block(['except Exception as error:', '    Logger.registrar(error)', '',
                '# Exemplo registrado no ambiente local:', 'ERROR - Erro ao inicializar o banco',
                "2003: Can't connect to MySQL server", "on 'localhost:3306'"], 48, 145, 535, 245, 16)
    paragraph('Verificado', 622, 369, 280, 22, GREEN, True)
    paragraph('Sintaxe e importação dos módulos; interface com dados de demonstração; geração e leitura dos PDFs.', 622, 331, 280, 17)
    paragraph('A validar com MySQL', 622, 224, 280, 22, BLUE, True)
    paragraph('A última conexão foi recusada. Login, CRUD, persistência e isolamento precisam de conferência com o servidor ativo.', 622, 186, 280, 17)
    paragraph('As capturas mostram os widgets reais com um adaptador de dados em memória; '
              'não comprovam autenticação nem persistência no MySQL.', 48, 97, 864, 15)
    end()

    # 15 — Execução
    start('Como executar no computador da apresentação', 'Prepare o ambiente e inicie o servidor antes de abrir a aplicação.', 'EXECUÇÃO')
    text('01  Preparar Python 3.12 e dependências', 48, 369, 21, INK, True)
    code_block(['py -3.12 -m venv .venv', r'.\.venv\Scripts\python.exe -m pip install -r requirements.txt'], 48, 259, 864, 89, 17)
    text('02  Iniciar o MySQL e conferir DB_CONFIG', 48, 226, 21, INK, True)
    paragraph('Padrão local: localhost:3306 · root · senha vazia · estoque_db.<br/>'
              'Ajuste esses dados em database.py conforme seu servidor.', 48, 208, 864, 17)
    text('03  Abrir o sistema', 48, 130, 21, INK, True)
    code_block([r'.\.venv\Scripts\python.exe main.py'], 48, 54, 570, 56, 18)
    paragraph('Login inicial<br/>admin / admin123', 663, 110, 249, 18, INK, True)
    end()

    # 16 — Demonstração
    start('Demonstração guiada · 3 minutos', 'Execute este roteiro com o MySQL configurado e conectado.', 'DEMONSTRAÇÃO')
    for index, (title, body) in enumerate([
        ('Entrar e consultar', 'Login válido → Produtos → Dashboard.'),
        ('Criar e editar', 'Webcam USB: cadastrar 10 e editar para 15.'),
        ('Excluir e conferir', 'Excluir o produto e consultar ENTRADA 10, ENTRADA 5 e SAIDA 15.'),
        ('Mostrar as regras', 'Tentar saída maior que o saldo; explicar o aviso e abrir error.log.'),
        ('Confirmar persistência', 'Reabrir o aplicativo e conferir que os dados continuam no banco.'),
        ('Trocar de conta', 'Sair, entrar em outra conta e demonstrar a separação dos estoques.'),
    ]):
        y = 289 - (index // 2) * 109
        x = 48 + (index % 2) * 444
        rect(x, y, 420, 94, '#ffffff', LINE)
        text(f'0{index+1}', x + 16, y + 63, 13, BLUE, True)
        text(title, x + 51, y + 62, 18, INK, True)
        paragraph(body, x + 51, y + 47, 349, 14)
    end()

    # 17 — Encerramento
    start('O que o projeto reúne', 'Requisitos implementados e materiais preparados para a entrega.', 'ENCERRAMENTO', dark=True)
    items = ['Login e múltiplas janelas', 'CRUD completo de produtos', 'MySQL e relações entre tabelas',
             'Gráficos com biblioteca extra', 'POO e módulos separados', 'Arquivo de erros e documentação']
    for i, item in enumerate(items):
        x = 48 + (i % 2) * 444
        y = 347 - (i // 2) * 68
        rect(x, y - 16, 420, 49, '#233857', radius=8)
        text(item, x + 16, y, 17, '#ffffff', True)
    paragraph('Entregáveis', 48, 154, 230, 18, '#9dbdff', True)
    paragraph('Código Python + SQL no GitHub · documentação PDF · slides PDF', 48, 121, 860, 19, '#e0eaff')
    text('Perguntas?', 48, 61, 26, '#ffffff', True)
    end()
    if number != 17:
        raise ValueError(f'Esperados 17 slides; encontrados {number}.')
    pdf.save()
    return output
