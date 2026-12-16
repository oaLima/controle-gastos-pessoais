from finance_storage import add_expenses, load_records
from main import registrar_gastos


# Coordena o cadastro e o salvamento dos registros no CSV.
def main():
    novos_gastos = registrar_gastos()

    # Evita regravar o CSV quando nenhum gasto foi cadastrado.
    if not novos_gastos:
        print("Nenhum novo gasto; o CSV não foi alterado.")
        return

    add_expenses(load_records(), novos_gastos)

if __name__ == "__main__":
    main()