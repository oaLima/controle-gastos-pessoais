import pandas as pd
import os
from main import registrar_gastos
from app import sincronizar_planilha_google

# Coordena o cadastro, o salvamento no CSV e a sincronização.
def main():
    novos_gastos = registrar_gastos()

    # Evita regravar o CSV ou sincronizar quando nenhum gasto foi cadastrado.
    if not novos_gastos:
        print("Nenhum novo gasto; CSV e planilha não foram alterados.")
        return

    novos_gastos_df = pd.DataFrame(
        novos_gastos, columns=["categoria", "valor", "descricao"]
    )
    caminho_csv = 'registros.csv'

    # Combina os registros novos com os já salvos.
    if os.path.exists(caminho_csv):
        gastos_existentes_df = pd.read_csv(caminho_csv)
        gastos_completos_df = pd.concat(
            [gastos_existentes_df, novos_gastos_df], ignore_index=True
        )
    else:
        gastos_completos_df = novos_gastos_df

    gastos_completos_df.to_csv(caminho_csv, index=False, encoding="utf-8")

    # Envia o CSV atualizado para a planilha.
    sincronizar_planilha_google()


if __name__ == "__main__":
    main()