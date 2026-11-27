from pathlib import Path
from math import atan2, cos, sin, pi
from reportlab.graphics.shapes import Drawing, Rect, String, Line, PolyLine
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether, Image, Preformatted
)

ROOT = Path(__file__).resolve().parent

styles = getSampleStyleSheet()
TITLE = ParagraphStyle('TitleX', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=25, leading=30, textColor=colors.HexColor('#1f2937'), alignment=TA_CENTER, spaceAfter=10)
SUB = ParagraphStyle('SubX', parent=styles['Normal'], fontName='Helvetica', fontSize=11, leading=16, textColor=colors.HexColor('#6b7280'), alignment=TA_CENTER, spaceAfter=18)
H1 = ParagraphStyle('H1X', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=17, leading=21, textColor=colors.HexColor('#1f2937'), spaceBefore=4, spaceAfter=9)
H2 = ParagraphStyle('H2X', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=12, leading=15, textColor=colors.HexColor('#2563eb'), spaceBefore=7, spaceAfter=5)
BODY = ParagraphStyle('BodyX', parent=styles['BodyText'], fontName='Helvetica', fontSize=9.5, leading=14, textColor=colors.HexColor('#374151'), spaceAfter=7)
SMALL = ParagraphStyle('SmallX', parent=BODY, fontSize=8, leading=11)
CODE = ParagraphStyle('CodeX', parent=BODY, fontName='Courier', fontSize=8, leading=11, backColor=colors.HexColor('#f3f4f6'), borderPadding=6)


def header_footer(canvas, doc):
    canvas.saveState()
    w, h = doc.pagesize
    canvas.setFillColor(colors.HexColor('#2563eb'))
    canvas.rect(0, h - 4*mm, w, 4*mm, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor('#6b7280'))
    canvas.setFont('Helvetica', 7)
    canvas.drawString(18*mm, 10*mm, 'StockFlow - Sistema de Controle de Estoque')
    canvas.drawRightString(w - 18*mm, 10*mm, f'Pagina {doc.page}')
    canvas.restoreState()


def p(text, style=BODY):
    return Paragraph(text, style)


def code(text):
    return Preformatted(text, CODE)


def class_diagram():
    """UML vetorial: atributos, metodos e dependencias do codigo atual."""
    drawing = Drawing(480, 480)
    ink = colors.HexColor('#374151')
    accent = colors.HexColor('#2563eb')

    def box(x, y, width, height, title, attributes, methods):
        drawing.add(Rect(x, y, width, height, fillColor=colors.white, strokeColor=ink))
        drawing.add(Rect(x, y + height - 25, width, 25,
                         fillColor=colors.HexColor('#e5edff'), strokeColor=ink))
        drawing.add(String(x + width / 2, y + height - 17, title,
                           fontName='Helvetica-Bold', fontSize=10, textAnchor='middle'))
        cursor = y + height - 39
        for text in attributes:
            drawing.add(String(x + 8, cursor, text, fontName='Helvetica', fontSize=8))
            cursor -= 13
        drawing.add(Line(x, cursor + 5, x + width, cursor + 5, strokeColor=ink))
        cursor -= 10
        for text in methods:
            drawing.add(String(x + 8, cursor, text, fontName='Helvetica', fontSize=8))
            cursor -= 13

    def arrow(points, label, label_x, label_y):
        drawing.add(PolyLine(points, strokeColor=accent, strokeWidth=1.1, strokeDashArray=[4, 3]))
        x0, y0, x1, y1 = points[-4:]
        angle = atan2(y1 - y0, x1 - x0)
        for delta in (-pi / 6, pi / 6):
            drawing.add(Line(x1, y1, x1 - 8 * cos(angle + delta),
                             y1 - 8 * sin(angle + delta), strokeColor=accent))
        drawing.add(String(label_x, label_y, label, fontName='Helvetica', fontSize=8, fillColor=accent))

    box(5, 310, 205, 160, 'LoginWindow',
        ['- root', '- database', '- on_success'],
        ['+ build()', '+ login()', '+ open_registration()'])
    box(270, 285, 205, 185, 'MainWindow',
        ['- root / window', '- database', '- on_logout'],
        ['+ show_dashboard()', '+ show_products()', '+ open_product_form()',
         '+ show_movements()', '+ logout()'])
    box(5, 15, 235, 245, 'DatabaseManager',
        ['- config', '- current_user_id'],
        ['+ connect() / initialize_database()', '+ authenticate_user() / create_user()',
         '+ set_current_user() / clear_current_user()', '+ list_products() / get_product()',
         '+ create_product() / update_product()', '+ delete_product()',
         '+ add_stock() / remove_stock()', '+ list_movements() / dashboard_stats()',
         '- _write_backup()'])
    box(290, 40, 180, 110, 'Logger', [],
        ['+ configurar() [static]', '+ registrar(error) [static]'])
    arrow([100, 310, 100, 260], 'consulta', 111, 281)
    arrow([320, 285, 320, 275, 200, 275, 200, 260], 'consulta / altera', 235, 264)
    arrow([475, 350, 480, 350, 480, 175, 380, 175, 380, 150], 'registra erros', 386, 185)
    arrow([210, 380, 250, 380, 250, 95, 290, 95], 'registra erros', 255, 164)
    return drawing


def screenshot(filename, caption, max_height=97*mm):
    path = ROOT / 'docs' / 'imagens' / filename
    if not path.is_file():
        raise FileNotFoundError(f'Captura ausente: {path}. Execute docs/capturar_telas.py.')
    image = Image(str(path))
    scale = min(174*mm / image.imageWidth, max_height / image.imageHeight)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    return KeepTogether([image, Spacer(1, 2*mm), p(caption, SMALL), Spacer(1, 3*mm)])


def make_documentation():
    path = ROOT / 'documentacao.pdf'
    doc = SimpleDocTemplate(str(path), title='StockFlow - Documentacao do projeto', pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=18*mm, bottomMargin=18*mm)
    story = []
    story += [Spacer(1, 32*mm), p('STOCKFLOW', TITLE), p('Documentacao do prototipo - Sistema de Controle de Estoque', SUB)]
    story += [p('Python + Tkinter + MySQL + Matplotlib', ParagraphStyle('Tech', parent=SUB, fontSize=12, textColor=colors.HexColor('#1f2937'))), Spacer(1, 25*mm)]
    story += [p('Objetivo', H1), p('O StockFlow e um prototipo desktop criado para demonstrar um sistema simples de controle de estoque. O projeto concentra cadastro de produtos, movimentacoes, indicadores e grafico em uma aplicacao pequena e facil de explicar.', BODY)]
    story += [p('1. Introducao', H1), p('A aplicacao possui uma janela de login e uma janela principal. Cada conta autenticada acessa somente seus proprios produtos e movimentacoes; contas novas comecam com estoque vazio. Depois da autenticacao, o usuario pode consultar o dashboard e realizar o CRUD de produtos. O historico e automatico: o cadastro registra a quantidade inicial como entrada, a edicao registra apenas a diferenca como entrada ou saida, e a exclusao registra a quantidade restante como saida. O historico continua visivel mesmo depois da exclusao do produto.', BODY)]
    story += [p('2. Atendimento aos criterios do trabalho', H1)]
    data = [
        [p('<b>Criterio</b>', SMALL), p('<b>Como foi atendido</b>', SMALL)],
        [p('Multiplas janelas', SMALL), p('Login, janela principal e formularios secundarios para cadastro/edicao.', SMALL)],
        [p('MySQL', SMALL), p('DatabaseManager cria/acessa estoque_db e filtra produtos e movimentacoes pelo usuario_id da sessao.', SMALL)],
        [p('CRUD completo', SMALL), p('Create, Read, Update e Delete implementados para produtos.', SMALL)],
        [p('Grafico', SMALL), p('Matplotlib incorpora graficos de estoque, entradas x saidas e valor bruto das saidas.', SMALL)],
        [p('Log de erros', SMALL), p('Logger registra excecoes em error.log com data, hora e detalhes.', SMALL)],
        [p('POO', SMALL), p('Classes DatabaseManager, LoginWindow, MainWindow e Logger organizam as responsabilidades.', SMALL)],
        [p('Biblioteca extra', SMALL), p('Matplotlib e mysql-connector-python.', SMALL)],
        [p('Documentacao', SMALL), p('Este PDF explica objetivo, arquitetura, banco, execucao e demonstracao.', SMALL)],
    ]
    t = Table(data, colWidths=[45*mm, 125*mm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5e7eb')),
        ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#d1d5db')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    story += [t, PageBreak()]
    story += [p('3. Arquitetura do projeto', H1), p('A aplicacao separa responsabilidades em modulos. main.py inicia o sistema. LoginWindow cuida da autenticacao. MainWindow concentra a interface e as funcionalidades. DatabaseManager concentra as operacoes no MySQL. Logger centraliza o registro de erros.', BODY)]
    arch = [
        [p('<b>Arquivo / classe</b>', SMALL), p('<b>Responsabilidade</b>', SMALL)],
        [p('main.py', SMALL), p('Inicializar Logger, banco e janela de login.', SMALL)],
        [p('database.py / DatabaseManager', SMALL), p('Conexao, migracao do banco, autenticacao e consultas filtradas por usuario_id.', SMALL)],
        [p('login.py / LoginWindow', SMALL), p('Formulario de login e validacao de usuario e senha.', SMALL)],
        [p('gui.py / MainWindow', SMALL), p('Dashboard, produtos, formularios e historico de movimentacoes.', SMALL)],
        [p('logger.py / Logger', SMALL), p('Registro das excecoes no arquivo error.log.', SMALL)],
    ]
    t2 = Table(arch, colWidths=[58*mm, 112*mm])
    t2.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5e7eb')),
        ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#d1d5db')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    story += [t2, p('4. Banco de dados', H1)]
    story += [p('Tabelas utilizadas:', H2), p('usuarios - contas de acesso.<br/>produtos - cadastro, saldo atual e usuario_id (dono do registro).<br/>movimentacoes - historico, usuario_id e referencia opcional ao produto.', BODY)]
    story += [p('Cada produto e cada movimentacao pertence a uma conta por meio de usuario_id. As consultas do DatabaseManager filtram pelo usuario autenticado, evitando que uma conta veja ou altere o estoque de outra. O nome e unico dentro de cada conta, e contas diferentes podem cadastrar produtos com o mesmo nome.', BODY)]
    story += [p('Relacionamento: produtos.usuario_id e movimentacoes.usuario_id referenciam usuarios.id. movimentacoes.produto_id referencia produtos.id com ON DELETE SET NULL, e produto_nome guarda o nome no momento da movimentacao. Assim, o historico da propria conta sobrevive a exclusoes. Dados de bancos antigos sem proprietario sao associados ao admin durante a migracao.', BODY)]
    story += [p('5. CRUD de produtos', H1), p('<b>Create:</b> cadastra um produto.<br/><b>Read:</b> lista e consulta produtos.<br/><b>Update:</b> altera os dados de um produto.<br/><b>Delete:</b> exclui o produto selecionado.', BODY)]
    story += [p('6. Movimentacoes', H1), p('Ao cadastrar um produto com quantidade inicial maior que zero, o sistema registra uma ENTRADA. Ao editar, somente a diferenca de quantidade vira ENTRADA ou SAIDA. Ao excluir, a quantidade restante e registrada como SAIDA antes da exclusao. O sistema impede quantidade negativa e o historico mostra as 50 movimentacoes mais recentes.', BODY)]
    story += [PageBreak(), p('7. Diagrama de classes (UML)', H1)]
    story += [p('As setas tracejadas indicam dependencias entre classes; + indica um membro publico e - um membro interno. Sao mostrados os principais membros, sem listar todos os widgets.', BODY), class_diagram()]
    story += [p('Inicializacao e comunicacao', H2), p('main.py cria DatabaseManager e LoginWindow. Apos autenticar, define o usuario ativo e cria MainWindow com o mesmo objeto de banco. LoginWindow e MainWindow consultam esse objeto; os erros tratados pela interface sao encaminhados a Logger. DatabaseManager acessa o MySQL por mysql-connector-python e grava o backup JSON.', BODY)]
    story += [p('Principais metodos', H2), p('<b>initialize_database():</b> cria/migra o esquema e prepara a conta inicial. <b>authenticate_user():</b> verifica o hash da senha. <b>create/update/delete_product():</b> alteram produtos e registram movimentacoes. <b>show_dashboard():</b> incorpora os graficos. <b>registrar():</b> grava a excecao e seu traceback no log.', BODY)]

    story += [PageBreak(), p('8. Instalacao e configuracao', H1)]
    story += [p('8.1. Preparar o Python (Windows / PowerShell)', H2)]
    story += [p('Instale Python 3.12 com Tcl/Tk e pip. A documentacao foi gerada com essa versao. Abra o PowerShell na pasta que contem main.py. Os comandos abaixo usam o Python do ambiente virtual diretamente, sem exigir ativacao do ambiente.', BODY)]
    story += [code('py -3.12 --version\npy -3.12 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt')]
    story += [p('Se o comando py nao existir, use python no lugar de py -3.12, apos conferir python --version. No VS Code, selecione .venv/Scripts/python.exe como interpretador.', BODY)]
    story += [p('Dependencias', H2), p('<b>mysql-connector-python:</b> conexao com o banco. <b>matplotlib:</b> graficos incorporados ao Tkinter. <b>reportlab:</b> geracao dos PDFs. Tkinter faz parte da instalacao do Python com Tcl/Tk.', BODY)]
    story += [code('.\\.venv\\Scripts\\python.exe -c "import tkinter, mysql.connector, matplotlib"')]
    story += [p('8.2. Iniciar o servidor MySQL', H2), p('Use um servidor MySQL local. Se estiver usando XAMPP, abra o painel e inicie o servico de banco; Apache nao e necessario para executar o aplicativo. Em uma instalacao MySQL independente, inicie o servico do MySQL no Windows. Confira a porta configurada no servidor; o projeto usa 3306 por padrao.', BODY)]
    story += [p('8.3. Ajustar a conexao em database.py', H2), p('Edite o dicionario DB_CONFIG com os dados do seu servidor. O exemplo abaixo corresponde a uma instalacao local com usuario root sem senha; se houver senha configurada, preencha password com a senha correta.', BODY)]
    story += [code('DB_CONFIG = {\n    "host": "localhost",\n    "port": 3306,\n    "user": "root",\n    "password": "",\n    "database": "estoque_db",\n}')]
    story += [p('host e o endereco do servidor; port e a porta TCP; user/password sao as credenciais do MySQL; database e o nome do banco. Essas credenciais sao diferentes do login admin/admin123 usado na interface.', BODY)]

    story += [PageBreak(), p('8. Instalacao e configuracao (continuacao)', H1)]
    story += [p('8.4. Criar o banco e executar', H2), p('Com o servidor ligado e DB_CONFIG ajustado, execute:', BODY)]
    story += [code('.\\.venv\\Scripts\\python.exe main.py')]
    story += [p('Na primeira abertura, initialize_database() cria estoque_db, usuarios, produtos e movimentacoes, alem da conta admin e dos produtos de exemplo. O usuario do MySQL precisa ter permissao para criar o banco/tabelas, alterar a estrutura e executar SELECT, INSERT, UPDATE e DELETE. Em bancos existentes, faca um backup antes de abrir uma versao que aplique migracoes.', BODY)]
    story += [p('<b>Login inicial da aplicacao:</b> usuario admin; senha admin123. Em uma base existente, essa senha so funciona se a conta inicial nao tiver sido alterada.', BODY)]
    story += [p('Alternativa: importar banco.sql', H2), p('Para uma instalacao nova, abra banco.sql no MySQL Workbench conectado ao servidor e execute o script completo. Ele ja inclui CREATE DATABASE e USE estoque_db. Outra opcao e abrir o cliente mysql e usar SOURCE com o caminho absoluto do arquivo:', BODY)]
    story += [code('mysql -h localhost -P 3306 -u root -p\nSOURCE E:/programacao/EstoqueTK/banco.sql;')]
    story += [p('Substitua o caminho acima pelo local do seu projeto e informe a senha do MySQL quando solicitada; para root sem senha, pressione Enter. Ajuste host, porta e usuario se necessario. A importacao manual nao e obrigatoria: a aplicacao prepara o banco automaticamente. banco.sql descreve uma instalacao nova; migracoes de estruturas antigas sao feitas pelo programa.', BODY)]
    story += [p('8.5. Problemas comuns', H2)]
    errors = [
        ['Sintoma', 'Verificacao / solucao'],
        ['ModuleNotFoundError', 'Reinstale requirements.txt com o Python da .venv e execute main.py com esse mesmo interpretador.'],
        ['Erro 2003 / conexao recusada', 'Confira se o servidor esta iniciado e se host e porta de DB_CONFIG correspondem ao servidor.'],
        ['Erro 1045 / Access denied', 'Confira usuario, senha e autorizacao de acesso do usuario MySQL.'],
        ['Permissao negada ao criar/alterar', 'Use uma conta MySQL com privilegios para a inicializacao e as migracoes do esquema.'],
        ['Login recusado na interface', 'Use uma conta da tabela usuarios. As credenciais MySQL nao substituem o login da aplicacao.'],
        ['Outro erro', 'Consulte error.log na pasta do projeto; ele inclui data, hora e traceback.'],
    ]
    table = Table([[p(c, SMALL) for c in row] for row in errors], colWidths=[52*mm, 122*mm], repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e5e7eb')), ('GRID', (0, 0), (-1, -1), .4, colors.HexColor('#d1d5db')), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
    story += [table]

    story += [PageBreak(), p('9. Exemplos de uso e telas', H1)]
    story += [p('<b>Origem das imagens:</b> capturas dos widgets reais de LoginWindow e MainWindow, executados com o adaptador DadosDemonstracao de docs/capturar_telas.py. Os dados sao ficticios e ficam em memoria; estas imagens demonstram a interface e seus callbacks, sem validar autenticacao, conexao, transacoes ou persistencia no MySQL.', SMALL)]
    story += [screenshot('01_login.png', '<b>Figura 1 - Login.</b> Informe usuario e senha e clique em ENTRAR. Criar outra conta abre o formulario de cadastro.', 85*mm)]
    story += [screenshot('02_dashboard.png', '<b>Figura 2 - Dashboard.</b> Os dados de demonstracao mostram 3 produtos, 36 unidades e 1 produto em estoque baixo. Role a tela para consultar os demais graficos.', 100*mm)]

    story += [PageBreak(), p('9.1. Consultar e cadastrar produtos', H1)]
    story += [p('Em Produtos, consulte nome, categoria, quantidade, preco e estoque minimo. Para cadastrar, clique em Novo produto, preencha os campos e clique em Salvar. Nome e categoria sao normalizados para minusculas e sem acentos.', BODY)]
    story += [screenshot('03_produtos.png', '<b>Figura 3 - Consulta (Read).</b> A linha do mouse e destacada porque possui 4 unidades, abaixo do minimo de 5.', 94*mm)]
    story += [screenshot('04_cadastro.png', '<b>Figura 4 - Cadastro (Create).</b> Exemplo: Webcam USB; Acessorios; quantidade 10; preco R$ 120,00; estoque minimo 3.', 100*mm)]

    story += [PageBreak(), p('9.2. Conferir o cadastro e editar', H1)]
    story += [p('Depois de salvar, webcam usb aparece na listagem com 10 unidades. Para editar, selecione sua linha e clique em Editar selecionado; altere a quantidade para 15 e salve. A diferenca de 5 unidades gera uma nova entrada.', BODY)]
    story += [screenshot('05_cadastrado.png', '<b>Figura 5 - Resultado do cadastro.</b> O quarto produto aparece com o nome normalizado e a quantidade inicial de 10 unidades.', 96*mm)]
    story += [screenshot('06_edicao.png', '<b>Figura 6 - Edicao (Update).</b> O formulario existente e preenchido com os dados do produto; o exemplo altera a quantidade total para 15.', 100*mm)]

    story += [PageBreak(), p('9.3. Conferir a edicao e excluir', H1)]
    story += [p('Confira o saldo de 15 unidades. Para excluir, selecione webcam usb, clique em Excluir selecionado e confirme. A exclusao remove o produto da lista e registra a saida das 15 unidades restantes, mantendo seu historico.', BODY)]
    story += [screenshot('07_editado.png', '<b>Figura 7 - Resultado da edicao.</b> A coluna Quantidade agora mostra 15 para webcam usb.', 97*mm)]
    story += [screenshot('08_excluido.png', '<b>Figura 8 - Resultado da exclusao (Delete).</b> webcam usb deixa a listagem; os tres produtos iniciais permanecem.', 97*mm)]

    story += [PageBreak(), p('9.4. Historico e validacoes', H1)]
    story += [screenshot('09_historico.png', '<b>Figura 9 - Historico apos as operacoes.</b> Para webcam usb aparecem ENTRADA 10 (cadastro), ENTRADA 5 (edicao) e SAIDA 15 (exclusao), apresentadas da mais recente para a mais antiga.', 108*mm)]
    story += [p('Ajuste rapido de estoque', H2), p('Na tela Produtos, escolha um produto no seletor e informe uma quantidade positiva para entrada ou negativa para saida. Exemplo: 5 adiciona cinco unidades; -2 retira duas. Uma retirada maior que o saldo e recusada. Saidas pelo ajuste negativo guardam o preco unitario para o grafico de valor bruto; correcao pelo formulario e exclusao nao sao tratadas como venda.', BODY)]
    story += [p('Conferencia com banco real antes da entrega', H2), p('Execute main.py conectado ao MySQL e confira: login valido e senha incorreta; cadastro, listagem, edicao e exclusao; historico; recusa de campos vazios e quantidade negativa; graficos; sair da conta e entrar novamente. Reinicie a aplicacao para confirmar a persistencia e use outra conta para conferir o isolamento dos dados. As capturas deste documento nao substituem essa verificacao.', BODY)]
    story += [p('10. Manutencao da documentacao', H1), p('As cores da interface ficam em THEME (gui.py) e LOGIN_THEME (login.py). As imagens usadas neste PDF estao em docs/imagens. Para reproduzir as capturas no Windows e depois atualizar somente a documentacao:', BODY)]
    story += [code('.\\.venv\\Scripts\\python.exe docs/capturar_telas.py\n.\\.venv\\Scripts\\python.exe -c "import gerar_pdfs; gerar_pdfs.make_documentation()"')]
    story += [p('O script de capturas nao conecta ao banco nem altera os dados reais. Para gerar tambem os slides, execute gerar_pdfs.py. O roteiro em roteiro_apresentacao.md orienta a demonstracao de aproximadamente 20 minutos.', SMALL)]
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path


def make_presentation():
    path = ROOT / 'apresentacao.pdf'
    doc = SimpleDocTemplate(str(path), pagesize=landscape(A4), rightMargin=18*mm, leftMargin=18*mm, topMargin=14*mm, bottomMargin=14*mm)
    story = []
    slide_title = ParagraphStyle('SlideTitle', parent=H1, fontSize=22, leading=26, textColor=colors.HexColor('#1f2937'), spaceAfter=12)
    bullet = ParagraphStyle('Bullet', parent=BODY, fontSize=14, leading=20, leftIndent=10, bulletIndent=0, spaceAfter=7)
    center = ParagraphStyle('Center', parent=SUB, fontSize=12)

    slides = [
        ('STOCKFLOW', ['Sistema de Controle de Estoque', 'Python + Tkinter + MySQL + Matplotlib']),
        ('Problema e objetivo', ['Centralizar o cadastro de produtos.', 'Controlar o saldo atual do estoque.', 'Registrar automaticamente alteracoes de estoque no cadastro, edicao e exclusao.', 'Visualizar indicadores e um grafico.']),
        ('Funcionalidades', ['Login e cadastro de contas.', 'Cada conta ve somente seus produtos e movimentacoes.', 'Dashboard com produtos, unidades e estoque baixo.', 'CRUD completo de produtos.', 'Historico automatico de entradas e saidas.', 'Bloqueio de saida maior que o estoque.', 'Grafico com Matplotlib.']),
        ('Banco de dados', ['usuarios - autenticacao.', 'produtos possuem usuario_id e nome unico por conta.', 'movimentacoes tambem possuem usuario_id.', 'produto_id liga o historico ao produto quando ele existe.', 'Dados antigos sao migrados para o admin.']),
        ('POO e organizacao', ['DatabaseManager - MySQL e regras de dados.', 'LoginWindow - autenticacao.', 'MainWindow - interface.', 'Logger - registro de erros.', 'main.py - inicio da aplicacao.']),
        ('Demonstracao', ['Login -> Dashboard.', 'Cadastrar produto -> editar -> excluir.', 'Cadastrar -> conferir ENTRADA; editar -> conferir diferenca; excluir -> conferir SAIDA.', 'Tentar colocar quantidade negativa.', 'Mostrar historico e grafico.', 'Mostrar error.log.']),
        ('Codigo que vale explicar', ['Como o DatabaseManager abre conexao.', 'Como o CRUD usa INSERT, SELECT, UPDATE e DELETE.', 'Como cadastro, update_product e delete_product registram o historico automaticamente.', 'Como MainWindow troca as telas.', 'Como Logger grava excecoes.']),
        ('Conclusao', ['Protótipo pequeno, funcional e modular.', 'Todos os requisitos principais ficam demonstraveis.', 'A interface pode receber uma identidade visual propria do grupo.']),
    ]
    for i, (title, points) in enumerate(slides):
        story.append(Spacer(1, 18*mm))
        story.append(p(title, TITLE if i == 0 else slide_title))
        for point in points:
            story.append(p('• ' + point, bullet))
        if i == 0:
            story.append(Spacer(1, 12*mm))
            story.append(p('Trabalho de Aplicacao Tkinter com Banco de Dados MySQL', center))
        if i != len(slides) - 1:
            story.append(PageBreak())
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path

if __name__ == '__main__':
    make_documentation()
    make_presentation()
    print('PDFs atualizados.')
