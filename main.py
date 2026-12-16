import math
from datetime import date, datetime


# Coleta e valida os gastos informados pelo usuário.
def registrar_gastos():

    total = 0

    minimo = float('inf')
    maior = None

    gastos = []


    while True:
        resposta_inicio = input(
            "Gostaria de iniciar seus registros? (s/n): "
        ).strip().lower()
        if resposta_inicio in ('s', 'n'):
            break
        print("Digite 's' para iniciar ou 'n' para encerrar.")

    if resposta_inicio == 'n':
        print("Cadastro encerrado")
        return gastos

    while True:

        # Aceita a data no formato DDMMAAAA e repete até ser válida.
        while True:
            texto_data = input("Insira a data (ddmmaaaa): ").strip()
            try:
                if len(texto_data) != 8 or not texto_data.isdigit():
                    raise ValueError
                data = datetime.strptime(texto_data, "%d%m%Y").date()
                if data > date.today():
                    print("A data do gasto não pode ser futura.")
                    continue
                break
            except ValueError:
                print("Data inválida. Digite uma data existente no formato DDMMAAAA.")


        while True:
            categoria = input("Categoria: ").strip()
            if categoria:
                break
            print("Favor não deixe esse campo vazio")


        while True:
            try:
                valor = float(input("Qual foi o valor: "))
                if math.isfinite(valor) and valor > 0:
                    break
                else:
                        print("valor incorreto")
            except ValueError:
                    print("Valor incorreto")

        while True:
            descricao = input("Descrição: ").strip()
            if descricao:
                break
            print("Favor não deixe esse campo vazio")
    
        gasto = data, categoria, valor, descricao
    
        gastos.append(gasto)

        while True:
            resposta = input(
                "Gostaria de adicionar um novo registro? (s/n): "
            ).strip().lower()
            if resposta in ('s', 'n'):
                break
            print("Digite 's' para continuar ou 'n' para encerrar.")

        if resposta == 'n':
            print("Sem novos registros")
            break
        
    # Calcula e exibe o resumo dos gastos cadastrados.
    if gastos:
        for data, categoria, valor, descricao in gastos:
            total += valor
            print(categoria, valor, descricao)

        print(f"Gastos totais: {total}")

        while True:
            try:
                orcamento = float(input("Qual seu orçamento mensal?: "))
                if math.isfinite(orcamento) and orcamento >= 0:
                    break
                print("Informe seu orçamento: ")
            except ValueError:
                print("Informe um valor numérico válido.")

        saldo = orcamento - total

        for data, categoria, valor, descricao in gastos:
            minimo = min(minimo, valor)

            if maior is None or valor > maior:
                maior = valor

        media = total/len(gastos)

        totais = {}
        for data, categoria, valor, descricao in gastos:
            totais[categoria] = totais.get(categoria, 0.0) + valor


        if total < orcamento:
            print(f"Saldo restante: {saldo}")
        elif total == orcamento:
            print (f"Quanto foi gasto: {orcamento}")
        else:
            print(f"Saldo excedido: {saldo * -1}")

        print(f"Valor minimo é: {minimo}")
        print(f"Valor maior é: {maior}")
        print(f"Media de gastos {media:.2f}")
        print(f"Total por gastos: {totais}")

    else:
        print("Nada registrado")

    return gastos
