import math
from datetime import date
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parent / "dados_financeiros.csv"
DATA_COLUMNS = [
    "id",
    "tipo",
    "data",
    "categoria",
    "descricao",
    "valor",
    "meta_id",
    "nome",
    "mes",
    "valor_alvo",
]
EXPENSE_TYPE = "Gasto"
CONTRIBUTION_TYPE = "Aporte"
SPENDING_GOAL_TYPE = "Limite de gastos"
SAVINGS_GOAL_TYPE = "Meta de poupança"
GOAL_TYPES = [SPENDING_GOAL_TYPE, SAVINGS_GOAL_TYPE]
EXPENSE_COLUMNS = ["id", "data", "categoria", "valor", "descricao"]
GOAL_COLUMNS = ["id", "tipo", "nome", "categoria", "mes", "valor_alvo"]
CONTRIBUTION_COLUMNS = ["id", "meta_id", "data", "valor", "descricao"]


def load_records():
    """Carrega e valida os registros mistos do CSV principal."""
    if not DATA_FILE.exists():
        empty_records = pd.DataFrame(columns=DATA_COLUMNS)
        empty_records.to_csv(DATA_FILE, index=False, encoding="utf-8")
        return empty_records

    records = pd.read_csv(DATA_FILE)
    if list(records.columns) != DATA_COLUMNS:
        raise ValueError(
            "dados_financeiros.csv deve conter as colunas, nesta ordem: "
            + ", ".join(DATA_COLUMNS)
        )

    records["id"] = pd.to_numeric(records["id"], errors="raise")
    if (
        records["id"].isna().any()
        or records["id"].duplicated().any()
        or records["id"].mod(1).ne(0).any()
        or records["id"].le(0).any()
    ):
        raise ValueError("dados_financeiros.csv contém IDs inválidos ou duplicados.")

    valid_types = [EXPENSE_TYPE, CONTRIBUTION_TYPE, *GOAL_TYPES]
    if not records["tipo"].isin(valid_types).all():
        raise ValueError("dados_financeiros.csv contém tipos de registro inválidos.")
    return records


def expenses_from(records):
    """Extrai e prepara os gastos do arquivo financeiro unificado."""
    expenses = records.loc[records["tipo"] == EXPENSE_TYPE, EXPENSE_COLUMNS].copy()
    expenses["data"] = pd.to_datetime(expenses["data"], errors="coerce")
    expenses["valor"] = pd.to_numeric(expenses["valor"], errors="raise")
    expenses["categoria"] = expenses["categoria"].fillna("").astype(str).str.strip()
    expenses["descricao"] = expenses["descricao"].fillna("").astype(str).str.strip()
    if (
        expenses["data"].isna().any()
        or expenses["data"].dt.date.gt(date.today()).any()
        or not expenses["valor"].map(math.isfinite).all()
        or expenses["valor"].le(0).any()
        or expenses["categoria"].eq("").any()
        or expenses["descricao"].eq("").any()
    ):
        raise ValueError("dados_financeiros.csv contém gastos inválidos.")
    return expenses


def goals_from(records):
    """Extrai e valida metas de gastos e objetivos de poupança."""
    goals = records.loc[records["tipo"].isin(GOAL_TYPES), GOAL_COLUMNS].copy()
    goals["valor_alvo"] = pd.to_numeric(goals["valor_alvo"], errors="raise")
    goals["nome"] = goals["nome"].fillna("").astype(str).str.strip()
    goals["categoria"] = goals["categoria"].fillna("").astype(str).str.strip()
    goals["mes"] = goals["mes"].fillna("").astype(str)
    if (
        not goals["valor_alvo"].map(math.isfinite).all()
        or goals["valor_alvo"].le(0).any()
        or goals["nome"].eq("").any()
        or goals["mes"].str.fullmatch(r"\d{4}-\d{2}").eq(False).any()
        or pd.to_datetime(goals["mes"] + "-01", errors="coerce").isna().any()
        or (
            goals["tipo"].eq(SPENDING_GOAL_TYPE)
            & goals["categoria"].eq("")
        ).any()
    ):
        raise ValueError("dados_financeiros.csv contém metas inválidas.")
    return goals


def contributions_from(records, goals):
    """Extrai aportes e confirma o vínculo com uma meta de poupança."""
    contributions = records.loc[
        records["tipo"] == CONTRIBUTION_TYPE, CONTRIBUTION_COLUMNS
    ].copy()
    contributions["meta_id"] = pd.to_numeric(
        contributions["meta_id"], errors="raise"
    )
    contributions["data"] = pd.to_datetime(contributions["data"], errors="coerce")
    contributions["valor"] = pd.to_numeric(contributions["valor"], errors="raise")
    if (
        contributions["meta_id"].isna().any()
        or contributions["meta_id"].mod(1).ne(0).any()
        or contributions["meta_id"].le(0).any()
        or contributions["data"].isna().any()
        or contributions["data"].dt.date.gt(date.today()).any()
        or not contributions["valor"].map(math.isfinite).all()
        or contributions["valor"].le(0).any()
    ):
        raise ValueError("dados_financeiros.csv contém aportes inválidos.")
    contributions["descricao"] = (
        contributions["descricao"].fillna("").astype(str).str.strip()
    )

    savings_goal_ids = set(
        goals.loc[goals["tipo"] == SAVINGS_GOAL_TYPE, "id"].astype(int)
    )
    if not set(contributions["meta_id"].astype(int)).issubset(savings_goal_ids):
        raise ValueError("Há aportes associados a metas inexistentes ou não financeiras.")
    return contributions


def save_records(records):
    """Persiste o conjunto completo no CSV principal."""
    records[DATA_COLUMNS].to_csv(DATA_FILE, index=False, encoding="utf-8")


def _next_id(records):
    return int(records["id"].max()) + 1 if not records.empty else 1


def add_expenses(records, expenses):
    """Acrescenta gastos com IDs únicos no conjunto financeiro."""
    new_records = []
    next_id = _next_id(records)
    for offset, (expense_date, category, amount, description) in enumerate(expenses):
        new_records.append(
            {
                "id": next_id + offset,
                "tipo": EXPENSE_TYPE,
                "data": pd.Timestamp(expense_date).strftime("%Y-%m-%d"),
                "categoria": category,
                "descricao": description,
                "valor": amount,
                "meta_id": "",
                "nome": "",
                "mes": "",
                "valor_alvo": "",
            }
        )

    updated = pd.concat([records, pd.DataFrame(new_records)], ignore_index=True)
    save_records(updated)
    return updated


def add_expense(records, expense_date, category, amount, description):
    """Acrescenta um gasto individual ao CSV principal."""
    return add_expenses(records, [(expense_date, category, amount, description)])


def add_goal(records, goal_type, name, category, month, target):
    """Acrescenta uma meta ou objetivo com ID globalmente único."""
    new_record = pd.DataFrame(
        [
            {
                "id": _next_id(records),
                "tipo": goal_type,
                "data": "",
                "categoria": category,
                "descricao": "",
                "valor": "",
                "meta_id": "",
                "nome": name,
                "mes": month,
                "valor_alvo": target,
            }
        ]
    )
    updated = pd.concat([records, new_record], ignore_index=True)
    save_records(updated)
    return updated


def add_contribution(records, goal_id, contribution_date, amount, description):
    """Acrescenta um aporte associado a um objetivo de poupança."""
    new_record = pd.DataFrame(
        [
            {
                "id": _next_id(records),
                "tipo": CONTRIBUTION_TYPE,
                "data": pd.Timestamp(contribution_date).strftime("%Y-%m-%d"),
                "categoria": "",
                "descricao": description,
                "valor": amount,
                "meta_id": goal_id,
                "nome": "",
                "mes": "",
                "valor_alvo": "",
            }
        ]
    )
    updated = pd.concat([records, new_record], ignore_index=True)
    save_records(updated)
    return updated
