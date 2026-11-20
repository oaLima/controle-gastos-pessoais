# Controle de Gastos Pessoais

Projeto desenvolvido em Python com o objetivo de praticar conceitos fundamentais de programação através da criação de uma aplicação simples para registro e análise de gastos pessoais.

O projeto registra gastos, mantém os dados em CSV e sincroniza os registros com uma planilha do Google Sheets.

## Funcionalidades atuais

* Cadastro de múltiplos gastos;
* Validação dos campos e dos valores;
* Cálculo do total de gastos;
* Identificação do menor gasto;
* Identificação do maior gasto;
* Cálculo da média dos gastos;
* Cálculo do total gasto por categoria;
* Definição de orçamento mensal;
* Cálculo do saldo restante;
* Identificação de orçamento excedido;
* Salvamento cumulativo dos registros em `registros.csv`;
* Preparação e sincronização dos dados com uma planilha Google.

## Conceitos praticados

Durante o desenvolvimento da V2, foram utilizados e reforçados conceitos como:

* Variáveis;
* Listas;
* Tuplas;
* Dicionários;
* Estruturas `if/elif/else`;
* Estruturas `for` e `while`;
* `try/except` para tratamento de erros;
* Validação de entradas;
* Manipulação e análise de dados;
* Operações matemáticas;
* Organização do fluxo de execução.

## Como funciona

O usuário pode iniciar o cadastro de gastos e informar:

1. Categoria;
2. Valor;
3. Descrição.

Os dados informados são adicionados ao CSV e enviados à planilha após o cadastro.

O sistema apresenta informações como:

* Total gasto;
* Maior gasto;
* Menor gasto;
* Média dos gastos;
* Total por categoria;
* Situação em relação ao orçamento mensal.

Caso nenhum registro seja realizado, o programa mantém o CSV e a planilha sem alterações.

Para iniciar o fluxo, execute `python conection.py`. O arquivo `credentials.json` deve estar configurado localmente e a planilha compartilhada com a conta de serviço.

## Exemplo de funcionamento

```text
Gostaria de iniciar seus registros? (s/n): s

Categoria: Alimentação
Qual foi o valor: 45.90
Descrição: Almoço

Gostaria de adicionar um novo registro? (s/n): s

Categoria: Transporte
Qual foi o valor: 20
Descrição: Uber

Gostaria de adicionar um novo registro? (s/n): n

Gastos totais: 65.90

Qual seu orçamento mensal?: 500

Saldo restante: 434.10
Valor minimo é: 20.0
Valor maior é: 45.9
Media de gastos 32.95
Total por gastos: {
    'Alimentação': 45.9,
    'Transporte': 20.0
}
```

## Evolução do projeto

A evolução do projeto inclui validação, análise, persistência em CSV e sincronização com planilha.

**V1**

* Registro básico de gastos;
* Cálculo do total;
* Maior e menor gasto.

**Versão atual**

* Validação das entradas;
* Média dos gastos;
* Total por categoria;
* Orçamento mensal;
* Saldo restante;
* Persistência em CSV e sincronização com Google Sheets.

## Próximas melhorias

Como o projeto já persiste os dados em CSV e sincroniza com o Sheets, as próximas etapas podem ampliar o gerenciamento dos registros existentes.

Entre as funcionalidades planejadas estão:

* Editar registros;
* Excluir registros;
* Consultar registros armazenados;
* Aprimorar a preparação dos dados para análise e dashboard.

## Objetivo do projeto

Este projeto faz parte da minha jornada de aprendizado em Python e tem como objetivo transformar conceitos estudados em aplicações práticas.

A proposta é evoluir o projeto progressivamente, utilizando cada nova versão para aplicar novos conhecimentos e aumentar a complexidade da aplicação.

**Registro → Validação e análise → Persistência e sincronização**
