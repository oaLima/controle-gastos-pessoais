import gspread
import pandas as pd

# Conecta à planilha e envia os registros salvos no CSV.
def sincronizar_planilha_google():
    cliente_google = gspread.service_account(filename='credentials.json')

    planilha = cliente_google.open('teste').sheet1

    # Carrega e prepara os dados para envio.
    dados_df = pd.read_csv('registros.csv')

    dados_df['valor'] = pd.to_numeric(
        dados_df['valor'], errors='raise'
    ).fillna(0)

    dados_df['categoria'] = dados_df['categoria'].str.strip()
    dados_df['descricao'] = dados_df['descricao'].str.strip()
    dados_df['categoria'] = dados_df['categoria'].str.lower()
    dados_df['descricao'] = dados_df['descricao'].str.lower()

    # Impede enviar registros sem texto obrigatório ao dashboard.
    campos_texto = dados_df[['categoria', 'descricao']]
    if campos_texto.isna().any().any() or campos_texto.eq('').any().any():
        raise ValueError("O CSV contém categoria ou descrição vazia.")

    linhas_planilha = [dados_df.columns.values.tolist()] + dados_df.values.tolist()
    linhas_existentes = planilha.get_all_values()

    planilha.update(linhas_planilha)

    # Remove somente linhas antigas excedentes nas colunas dos registros.
    primeira_linha_excedente = len(linhas_planilha) + 1
    ultima_linha_existente = len(linhas_existentes)
    if primeira_linha_excedente <= ultima_linha_existente:
        planilha.batch_clear(
            [f"A{primeira_linha_excedente}:C{ultima_linha_existente}"]
        )
