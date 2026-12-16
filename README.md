# Controle Financeiro Pessoal

Aplicação local para registrar gastos, acompanhar valores guardados e visualizar metas financeiras. O projeto combina um fluxo de cadastro pelo terminal com um dashboard interativo feito em Streamlit.

## Funcionalidades

- Cadastro de gastos com data, categoria, valor e descrição;
- Validação para aceitar somente datas existentes, de hoje ou anteriores;
- Identificador único compartilhado entre gastos, metas e aportes;
- Dashboard com visão geral, filtros e histórico pesquisável;
- Indicadores de gastos e valores guardados;
- Gráficos de distribuição por categoria, maiores gastos e evolução financeira;
- Criação de limites mensais de gastos e objetivos de poupança;
- Registro de aportes vinculados a objetivos;
- Navegação lateral e temas claro e escuro;
- Dados persistidos localmente em um único arquivo CSV.

## Tecnologias

- Python
- Streamlit
- Pandas
- Plotly
- CSS

## Executar localmente

Requer Python 3.10 ou superior. No terminal, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Inicie o dashboard:

```powershell
python -m streamlit run dashboard.py
```

Para registrar gastos pelo terminal:

```powershell
python conection.py
```

O arquivo `dados_financeiros.csv` é criado automaticamente na primeira execução, se ainda não existir. O projeto inclui registros de demonstração nesse arquivo.

## Armazenamento

Os registros são mantidos em `dados_financeiros.csv`. A coluna `tipo` diferencia gastos, limites de gastos, metas de poupança e aportes. Cada linha tem um ID único; os aportes também guardam o ID da meta de poupança associada.

Este projeto é uma demonstração local: não se conecta a bancos ou ao Google Sheets, não tem autenticação nem sincronização entre usuários. A diferença entre o total guardado e o total gasto é apenas uma comparação dos lançamentos registrados, não um saldo bancário; receitas ainda não são controladas.

## Estrutura principal

| Arquivo | Responsabilidade |
| --- | --- |
| `dashboard.py` | Interface Streamlit, gráficos, filtros e formulários |
| `dashboard.css` | Estilos visuais responsivos e temas do dashboard |
| `finance_storage.py` | Leitura, validação e gravação do CSV |
| `main.py` | Coleta e validação de gastos pelo terminal |
| `conection.py` | Coordena cadastro pelo terminal e persistência |
| `dados_financeiros.csv` | Dados locais de demonstração e registros do usuário |

## Próximas melhorias

- Editar e excluir gastos e aportes;
- Adicionar controle de receitas;
- Incluir testes automatizados;
- Avaliar banco de dados e autenticação para suportar múltiplos usuários;
- Publicar o dashboard em um serviço de hospedagem.

## Objetivo

Projeto de portfólio para praticar Python, validação de dados, persistência em CSV, visualização de informações e desenvolvimento de interfaces com Streamlit.
