# Roteiro de apresentação — StockFlow

Acompanhe os 17 slides de `apresentacao.pdf`. Tempo planejado: **20 minutos**, incluindo 3 minutos para a demonstração. Os tempos são metas de ensaio.

| Slide | Assunto | Tempo | O que explicar |
|---|---|---|---|
| 1 | Abertura | 0:30 | Apresentar o grupo e o sistema de controle de estoque. |
| 2 | Problema e objetivo | 1:00 | Relacionar saldo disponível, histórico de alterações e indicadores. |
| 3 | Escopo e jornada | 1:00 | Explicar o caminho entre login, produtos, movimentações e dashboard. |
| 4 | Tecnologias | 1:00 | Diferenciar Tkinter, MySQL/Connector, Matplotlib, logging e ReportLab. |
| 5 | Login e contas | 1:00 | Mostrar os campos, o cadastro, o hash de senha e o estoque por usuário. |
| 6 | Consulta de produtos | 1:00 | Apontar as colunas, as ações do CRUD e o destaque de estoque baixo. |
| 7 | Cadastro e edição | 1:30 | Cadastrar 10 unidades de Webcam USB e editar para 15. A diferença é 5. |
| 8 | Histórico e exclusão | 1:30 | Explicar ENTRADA 10, ENTRADA 5 e SAIDA 15 e a preservação do histórico. |
| 9 | Dashboard | 1:00 | Explicar os indicadores e três gráficos. Valor bruto de saída não é lucro. |
| 10 | Banco relacional | 1:30 | Mostrar tabelas, chaves, relações e o proprietário de cada registro. |
| 11 | Classes e módulos | 1:30 | Explicar as quatro classes e a coordenação feita por main.py. |
| 12 | SQL e transações | 1:00 | Explicar parâmetros, usuario_id, FOR UPDATE, commit e rollback. |
| 13 | Validações | 1:00 | Citar campos obrigatórios, números, duplicidade, limite de retirada e contas. |
| 14 | Log e verificação | 1:00 | Mostrar o tratamento de exceções e diferenciar verificações de pendências. |
| 15 | Execução | 1:00 | Explicar ambiente virtual, dependências, DB_CONFIG, servidor e main.py. |
| 16 | Demonstração | 3:00 | Executar o roteiro abaixo com o MySQL funcionando. |
| 17 | Encerramento | 0:30 | Relacionar o projeto aos requisitos e indicar os três entregáveis. |

Reserve as perguntas para depois dos 20 minutos.

## Distribuição sugerida

- **Antonio:** contexto e interface, slides 1 a 6.
- **Artur C:** banco, classes, transações e execução, slides 10 a 12 e 15.
- **Eduardo:** CRUD, histórico, gráficos, validações e log, slides 7 a 9 e 13 a 14.
- **Grupo:** demonstração e encerramento, slides 16 e 17.

## Demonstração de 3 minutos

Prepare previamente duas contas e um produto com saldo disponível, sem dados pessoais. Use um nome de produto de teste que ainda não exista na conta escolhida.

1. **0:00–0:25:** fazer login e mostrar a listagem e os indicadores.
2. **0:25–1:10:** cadastrar Webcam USB com 10 unidades; editar o saldo para 15.
3. **1:10–1:40:** excluir o produto e conferir as três movimentações no histórico.
4. **1:40–2:10:** tentar retirar mais unidades do que o saldo de outro produto; mostrar o aviso e explicar `error.log`.
5. **2:10–2:35:** fechar e reabrir a aplicação; conferir que a exclusão e o histórico persistem.
6. **2:35–3:00:** sair da conta, entrar com a segunda e mostrar a separação dos dados.

Ensaie com o banco real antes da apresentação. Um registro existente em `error.log` pode ser usado para explicar o tratamento de falhas.

## Origem das imagens e verificações

As imagens foram capturadas dos widgets reais com dados fictícios em memória. O adaptador de `docs/capturar_telas.py` não usa MySQL. As imagens não comprovam autenticação, persistência, transações ou isolamento no banco real.

Foram conferidas a sintaxe/importação dos módulos, a interface com o adaptador e a geração/leitura dos PDFs. A última tentativa de conexão MySQL retornou conexão recusada em `localhost:3306`. O slide 14 registra essa situação. Atualize esse slide somente após executar e conferir as operações com o servidor funcionando.

## Atualizar somente os slides

Com as dependências instaladas e as capturas em `docs/imagens/`, execute na raiz:

```powershell
.\.venv\Scripts\python.exe -c "import gerar_pdfs; gerar_pdfs.make_presentation()"
```

O conteúdo e a diagramação estão em `slides_apresentacao.py`. O PDF final incorpora as imagens e pode ser aberto sem `docs/`; a pasta continua necessária para gerar novamente os arquivos.
