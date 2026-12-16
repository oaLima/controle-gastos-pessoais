from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from finance_storage import SAVINGS_GOAL_TYPE as GOAL_SAVINGS
from finance_storage import SPENDING_GOAL_TYPE as GOAL_SPENDING
from finance_storage import (
    add_contribution,
    add_expense,
    add_goal,
    contributions_from,
    expenses_from,
    goals_from,
    load_records,
    save_records,
)

CATEGORY_ALL = "Todas as categorias"


def build_goal_progress(expenses, goals, contributions):
    """Calcula gasto ou poupança acumulada para cada objetivo."""
    progress_rows = []
    for goal in goals.itertuples(index=False):
        if goal.tipo == GOAL_SPENDING:
            month_expenses = expenses[
                expenses["data"].dt.strftime("%Y-%m") == goal.mes
            ]
            if goal.categoria != CATEGORY_ALL:
                month_expenses = month_expenses[
                    month_expenses["categoria"] == goal.categoria
                ]
            current_value = month_expenses["valor"].sum()
            if current_value > goal.valor_alvo:
                status = "Limite excedido"
            elif current_value == goal.valor_alvo:
                status = "No limite"
            else:
                status = "Dentro do limite"
        else:
            current_value = contributions.loc[
                contributions["meta_id"] == goal.id, "valor"
            ].sum()
            if current_value >= goal.valor_alvo:
                status = "Meta alcançada"
            else:
                status = "Em andamento"

        percentage = (
            current_value / goal.valor_alvo * 100 if goal.valor_alvo else 0
        )

        progress_rows.append(
            {
                "id": int(goal.id),
                "tipo": goal.tipo,
                "nome": goal.nome,
                "categoria": goal.categoria,
                "mes": goal.mes,
                "valor_alvo": goal.valor_alvo,
                "valor_atual": current_value,
                "percentual": percentage,
                "restante": goal.valor_alvo - current_value,
                "status": status,
            }
        )

    return pd.DataFrame(
        progress_rows,
        columns=[
            "id",
            "tipo",
            "nome",
            "categoria",
            "mes",
            "valor_alvo",
            "valor_atual",
            "percentual",
            "restante",
            "status",
        ],
    )


def apply_theme(theme):
    """Aplica uma identidade visual consistente nos dois temas."""
    if theme == "Escuro":
        background = "#0b1120"
        surface = "#111a2b"
        elevated = "#172338"
        foreground = "#e7edf7"
        muted = "#9aa9bf"
        border = "rgba(148, 163, 184, .16)"
        input_background = "#0d1728"
        sidebar_background = "#080f1c"
        sidebar_foreground = "#e7edf7"
        sidebar_muted = "#91a0b7"
        plot_template = "plotly_dark"
    else:
        background = "#f3f6fb"
        surface = "#ffffff"
        elevated = "#f8faff"
        foreground = "#17243a"
        muted = "#65748b"
        border = "rgba(51, 65, 85, .12)"
        input_background = "#ffffff"
        sidebar_background = "#111d31"
        sidebar_foreground = "#e7edf7"
        sidebar_muted = "#91a0b7"
        plot_template = "plotly_white"

    stylesheet = Path(__file__).with_name("dashboard.css").read_text(
        encoding="utf-8"
    )
    st.markdown(
        f"""
        <style>
        :root {{
            --app-bg: {background};
            --surface: {surface};
            --surface-raised: {elevated};
            --foreground: {foreground};
            --muted: {muted};
            --border: {border};
            --input-bg: {input_background};
            --sidebar-bg: {sidebar_background};
            --sidebar-fg: {sidebar_foreground};
            --sidebar-muted: {sidebar_muted};
            --accent: #4778e6;
            --accent-hover: #3566d2;
        }}
        {stylesheet}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return plot_template


def format_currency(amount):
    """Apresenta um valor como reais no padrão brasileiro."""
    return f"R$ {amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


st.set_page_config(
    page_title="Controle Financeiro",
    page_icon="📊",
    layout="wide",
)

if "dashboard_theme" not in st.session_state:
    st.session_state.dashboard_theme = "Claro"

with st.sidebar:
    st.title("Controle financeiro")
    theme_icon = "🌙" if st.session_state.dashboard_theme == "Claro" else "☀️"
    theme_help = (
        "Ativar tema escuro"
        if st.session_state.dashboard_theme == "Claro"
        else "Ativar tema claro"
    )
    if st.button(theme_icon, help=theme_help, key="theme_toggle"):
        st.session_state.dashboard_theme = (
            "Escuro" if st.session_state.dashboard_theme == "Claro" else "Claro"
        )
        st.rerun()
    selected_theme = st.session_state.dashboard_theme
    st.markdown("#### Navegação")
    selected_page = st.radio(
        "Navegação",
        [
            "Visão geral",
            "Lançamentos",
            "Novo gasto",
            "Novo valor guardado",
            "Metas e objetivos",
        ],
        label_visibility="collapsed",
        key="dashboard_page",
    )

plot_template = apply_theme(selected_theme)

page_descriptions = {
    "Visão geral": "Uma leitura clara dos gastos, valores guardados e evolução financeira.",
    "Lançamentos": "Consulte e filtre seu histórico financeiro.",
    "Novo gasto": "Registre uma despesa e mantenha seu histórico atualizado.",
    "Novo valor guardado": "Registre aportes e acompanhe o progresso das metas.",
    "Metas e objetivos": "Defina limites de gastos e acompanhe seus objetivos de poupança.",
}
st.markdown(
    f"""
    <header class="page-heading">
        <div class="page-eyebrow">CONTROLE FINANCEIRO</div>
        <h1>{selected_page}</h1>
        <p>{page_descriptions[selected_page]}</p>
    </header>
    """,
    unsafe_allow_html=True,
)

try:
    records = load_records()
    expenses = expenses_from(records)
    goals = goals_from(records)
    contributions = contributions_from(records, goals)
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Não foi possível carregar os dados: {error}")
    st.stop()

if selected_page == "Visão geral":
    expense_months = expenses["data"].dropna().dt.strftime("%Y-%m").tolist()
    contribution_months = contributions["data"].dropna().dt.strftime("%Y-%m").tolist()
    available_months = sorted(
        set(expense_months + contribution_months), reverse=True
    )
    month_options = ["Todos os meses"] + available_months
    with st.container(border=True):
        filter_columns = st.columns([1, 1, 2])
        month_filter = filter_columns[0].selectbox("Período", month_options)

        period_expenses = expenses.copy()
        period_contributions = contributions.copy()
        if month_filter != "Todos os meses":
            period_expenses = period_expenses[
                period_expenses["data"].dt.strftime("%Y-%m") == month_filter
            ]
            period_contributions = period_contributions[
                period_contributions["data"].dt.strftime("%Y-%m") == month_filter
            ]

        category_options = [CATEGORY_ALL] + sorted(
            category for category in period_expenses["categoria"].unique() if category
        )
        category_filter = filter_columns[1].selectbox(
            "Categoria", category_options
        )
        filter_columns[2].markdown(
            '<div class="filter-note">Indicadores para o período selecionado</div>',
            unsafe_allow_html=True,
        )
    filtered_expenses = period_expenses.copy()
    if category_filter != CATEGORY_ALL:
        filtered_expenses = filtered_expenses[
            filtered_expenses["categoria"] == category_filter
        ]

    total_spent = period_expenses["valor"].sum()
    total_saved = period_contributions["valor"].sum()
    recorded_difference = total_saved - total_spent
    average_spent = (
        period_expenses["valor"].mean() if not period_expenses.empty else 0
    )

    metric_columns = st.columns(4)
    metric_columns[0].metric("Total gasto", format_currency(total_spent))
    metric_columns[1].metric("Total guardado", format_currency(total_saved))
    metric_columns[2].metric(
        "Guardado − gasto", format_currency(recorded_difference)
    )
    metric_columns[3].metric(
        "Média por gasto", format_currency(average_spent)
    )
    st.caption(
        "O filtro de categoria afeta os gráficos de gastos. Os indicadores financeiros "
        "consideram todas as categorias do período."
    )

    if filtered_expenses.empty:
        st.info("Ainda não há registros para os filtros selecionados.")
    else:
        st.subheader("Análise de gastos")
        category_totals = (
            filtered_expenses.groupby("categoria", as_index=False)["valor"]
            .sum()
            .sort_values("valor", ascending=False)
        )

        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.subheader("Composição dos gastos")
            category_pie = px.pie(
                category_totals,
                names="categoria",
                values="valor",
                hole=0.58,
                template=plot_template,
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            category_pie.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate=(
                    "%{label}<br>Gasto: R$ %{value:,.2f}"
                    "<br>Participação: %{percent}<extra></extra>"
                ),
            )
            category_pie.update_layout(
                showlegend=True,
                legend_title_text="Categorias",
                margin={"t": 20, "b": 20},
            )
            st.plotly_chart(category_pie, width="stretch")

        with chart_right:
            st.subheader("Maiores lançamentos")
            top_expenses = filtered_expenses.nlargest(10, "valor").copy()
            top_expenses["rotulo"] = (
                "#" + top_expenses["id"].astype(int).astype(str)
                + " · " + top_expenses["descricao"]
            )
            transaction_chart = px.bar(
                top_expenses.sort_values("valor"),
                x="valor",
                y="rotulo",
                orientation="h",
                template=plot_template,
                labels={"rotulo": "Lançamento", "valor": "Valor (R$)"},
                color_discrete_sequence=["#14b8a6"],
            )
            transaction_chart.update_traces(
                hovertemplate="%{y}<br>Valor: R$ %{x:,.2f}<extra></extra>"
            )
            transaction_chart.update_layout(
                xaxis_title="Valor (R$)",
                yaxis_title="",
                margin={"t": 20, "r": 30, "b": 20},
            )
            st.plotly_chart(transaction_chart, width="stretch")

    expense_by_month = (
        expenses.dropna(subset=["data"])
        .assign(mes=lambda frame: frame["data"].dt.strftime("%Y-%m"))
        .groupby("mes")["valor"]
        .sum()
    )
    saved_by_month = (
        contributions.dropna(subset=["data"])
        .assign(mes=lambda frame: frame["data"].dt.strftime("%Y-%m"))
        .groupby("mes")["valor"]
        .sum()
    )
    financial_months = sorted(set(expense_by_month.index) | set(saved_by_month.index))
    if financial_months:
        monthly_finances = pd.DataFrame(
            {
                "Mês": financial_months,
                "Gasto": [expense_by_month.get(month, 0) for month in financial_months],
                "Guardado": [saved_by_month.get(month, 0) for month in financial_months],
            }
        )
        monthly_finances["Guardado acumulado"] = monthly_finances["Guardado"].cumsum()
        monthly_finances["Gasto acumulado"] = monthly_finances["Gasto"].cumsum()
        monthly_finances["Diferença acumulada"] = (
            monthly_finances["Guardado acumulado"]
            - monthly_finances["Gasto acumulado"]
        )

        st.subheader("Tendência financeira")
        finance_chart, accumulation_chart = st.columns(2)
        with finance_chart:
            monthly_flow = px.line(
                monthly_finances,
                x="Mês",
                y=["Gasto", "Guardado"],
                markers=True,
                template=plot_template,
                color_discrete_map={
                    "Gasto": "#f97316",
                    "Guardado": "#10b981",
                },
                labels={"value": "Valor (R$)", "variable": "Movimento"},
            )
            monthly_flow.update_layout(
                yaxis_title="Valor (R$)",
                legend_title_text="",
                margin={"t": 20, "b": 20},
            )
            monthly_flow.update_traces(
                hovertemplate="%{x}<br>%{fullData.name}: R$ %{y:,.2f}<extra></extra>"
            )
            st.plotly_chart(monthly_flow, width="stretch")

        with accumulation_chart:
            cumulative_chart = px.line(
                monthly_finances,
                x="Mês",
                y=[
                    "Guardado acumulado",
                    "Gasto acumulado",
                    "Diferença acumulada",
                ],
                markers=True,
                template=plot_template,
                color_discrete_map={
                    "Guardado acumulado": "#10b981",
                    "Gasto acumulado": "#f97316",
                    "Diferença acumulada": "#3b82f6",
                },
                labels={"value": "Valor (R$)", "variable": "Acumulado"},
            )
            cumulative_chart.update_layout(
                yaxis_title="Valor (R$)",
                legend_title_text="",
                margin={"t": 20, "b": 20},
            )
            cumulative_chart.update_traces(
                hovertemplate="%{x}<br>%{fullData.name}: R$ %{y:,.2f}<extra></extra>"
            )
            st.plotly_chart(cumulative_chart, width="stretch")
        st.caption(
            "A diferença acumulada compara somente aportes e gastos registrados; "
            "o gráfico considera todo o histórico e não representa saldo bancário, "
            "pois receitas não são controladas."
        )

if selected_page == "Lançamentos":
    st.caption("Consulte os registros com busca, filtro de categoria e formatos legíveis.")

    transaction_filter_left, transaction_filter_right = st.columns([2, 1])
    with transaction_filter_left:
        search_text = st.text_input(
            "Buscar por descrição ou categoria",
            placeholder="Digite para filtrar os lançamentos",
        ).strip().casefold()
    with transaction_filter_right:
        ledger_categories = [CATEGORY_ALL] + sorted(
            category for category in expenses["categoria"].unique() if category
        )
        ledger_category = st.selectbox("Filtrar categoria", ledger_categories)

    ledger = expenses.copy()
    if search_text:
        matches = (
            ledger["descricao"].str.casefold().str.contains(search_text, na=False)
            | ledger["categoria"].str.casefold().str.contains(search_text, na=False)
        )
        ledger = ledger[matches]
    if ledger_category != CATEGORY_ALL:
        ledger = ledger[ledger["categoria"] == ledger_category]

    ledger = ledger.sort_values("data", ascending=False, na_position="last")
    ledger = ledger.rename(
        columns={
            "id": "ID",
            "data": "Data",
            "categoria": "Categoria",
            "descricao": "Descrição",
            "valor": "Valor",
        }
    )
    st.dataframe(
        ledger[["ID", "Data", "Categoria", "Descrição", "Valor"]],
        width="stretch",
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", format="%d"),
            "Data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"),
            "Categoria": st.column_config.TextColumn("Categoria"),
            "Descrição": st.column_config.TextColumn("Descrição"),
            "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
        },
    )
    st.caption(f"{len(ledger)} lançamento(s) exibido(s).")
    st.download_button(
        "Baixar lançamentos filtrados (CSV)",
        data=ledger.to_csv(index=False).encode("utf-8-sig"),
        file_name="lancamentos_filtrados.csv",
        mime="text/csv",
        disabled=ledger.empty,
    )

if selected_page == "Novo gasto":
    with st.form("expense_form", clear_on_submit=True):
        expense_date = st.date_input(
            "Data do gasto",
            value=date.today(),
            max_value=date.today(),
            format="DD/MM/YYYY",
        )
        category = st.text_input("Categoria", placeholder="Ex.: Alimentação")
        amount = st.number_input(
            "Valor (R$)",
            min_value=0.01,
            value=10.00,
            step=1.00,
            format="%.2f",
        )
        description = st.text_input("Descrição")
        submitted = st.form_submit_button("Salvar gasto", type="primary")

    if submitted:
        category = category.strip()
        if not category or not description.strip():
            st.error("Preencha a categoria e a descrição.")
        else:
            try:
                add_expense(
                    records, expense_date, category, amount, description.strip()
                )
                st.success("Gasto registrado com sucesso.")
                st.rerun()
            except OSError as error:
                st.error(f"Não foi possível salvar o gasto: {error}")

if selected_page == "Novo valor guardado":
    saving_goals = goals[goals["tipo"] == GOAL_SAVINGS]

    if saving_goals.empty:
        st.info("Crie primeiro uma meta de poupança na aba Metas e objetivos.")
    else:
        saving_goal_ids = saving_goals["id"].astype(int).tolist()
        goal_lookup = saving_goals.set_index("id")

        with st.form("contribution_form", clear_on_submit=True):
            selected_savings_goal_id = st.selectbox(
                "Objetivo de poupança",
                saving_goal_ids,
                format_func=lambda goal_id: (
                    f"{goal_lookup.loc[goal_id, 'nome']} (meta {int(goal_id)})"
                ),
            )
            contribution_date = st.date_input(
                "Data do aporte",
                value=date.today(),
                max_value=date.today(),
                format="DD/MM/YYYY",
            )
            contribution_amount = st.number_input(
                "Valor guardado (R$)",
                min_value=0.01,
                value=50.00,
                step=10.00,
                format="%.2f",
            )
            contribution_description = st.text_input(
                "Observação", placeholder="Ex.: transferência para reserva"
            )
            contribution_submitted = st.form_submit_button(
                "Registrar valor guardado", type="primary"
            )

        if contribution_submitted:
            try:
                add_contribution(
                    records,
                    selected_savings_goal_id,
                    contribution_date,
                    contribution_amount,
                    contribution_description.strip(),
                )
                st.success("Valor guardado registrado e associado à meta.")
                st.rerun()
            except OSError as error:
                st.error(f"Não foi possível registrar o aporte: {error}")

        st.markdown("#### Histórico de aportes")
        if contributions.empty:
            st.info("Ainda não há valores guardados registrados.")
        else:
            contribution_history = contributions.merge(
                saving_goals[["id", "nome"]],
                left_on="meta_id",
                right_on="id",
                suffixes=("", "_meta"),
            )
            contribution_history = contribution_history.rename(
                columns={
                    "data": "Data",
                    "nome": "Objetivo",
                    "descricao": "Observação",
                    "valor": "Valor guardado",
                    "id": "ID do aporte",
                }
            )
            st.dataframe(
                contribution_history[
                    ["ID do aporte", "Data", "Objetivo", "Observação", "Valor guardado"]
                ],
                width="stretch",
                hide_index=True,
                column_config={
                    "Data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"),
                    "Valor guardado": st.column_config.NumberColumn(
                        "Valor guardado", format="R$ %.2f"
                    ),
                },
            )

if selected_page == "Metas e objetivos":
    st.caption(
        "Crie limites para os gastos ou objetivos de poupança com valor-alvo e prazo."
    )

    current_period = pd.Period(date.today(), freq="M")
    available_goal_months = pd.period_range(
        start=current_period - 12,
        end=current_period + 24,
        freq="M",
    ).strftime("%Y-%m").tolist()
    available_goal_months = sorted(
        set(available_goal_months).union(goals["mes"].tolist())
    )

    selected_goal_type = st.radio(
        "Tipo de objetivo",
        [GOAL_SPENDING, GOAL_SAVINGS],
        horizontal=True,
        key="goal_type",
    )
    with st.form("goal_form", clear_on_submit=True):
        if selected_goal_type == GOAL_SPENDING:
            goal_category = st.text_input(
                "Categoria do limite",
                placeholder=f"Ex.: Alimentação ou {CATEGORY_ALL}",
            )
            goal_name = goal_category.strip()
        else:
            goal_name = st.text_input(
                "Nome do objetivo",
                placeholder="Ex.: Reserva de emergência",
            ).strip()
            goal_category = ""
        goal_period = st.selectbox(
            "Mês-alvo ou prazo",
            available_goal_months,
            index=available_goal_months.index(date.today().strftime("%Y-%m")),
        )
        goal_target = st.number_input(
            "Valor-alvo (R$)",
            min_value=0.01,
            value=500.00,
            step=50.00,
            format="%.2f",
        )
        goal_submitted = st.form_submit_button("Criar objetivo", type="primary")

    if goal_submitted:
        if selected_goal_type == GOAL_SPENDING:
            goal_category = goal_category.strip()
            goal_name = f"Limite: {goal_category}"
            duplicate_goal = (
                (goals["tipo"] == GOAL_SPENDING)
                & (goals["categoria"] == goal_category)
                & (goals["mes"] == goal_period)
            ).any()
        else:
            duplicate_goal = (
                (goals["tipo"] == GOAL_SAVINGS)
                & (goals["nome"].str.casefold() == goal_name.casefold())
                & (goals["mes"] == goal_period)
            ).any()

        if not goal_name:
            st.error("Informe o nome do objetivo ou a categoria.")
        elif duplicate_goal:
            st.error("Já existe um objetivo igual para esse mês.")
        else:
            try:
                add_goal(
                    records,
                    selected_goal_type,
                    goal_name,
                    goal_category,
                    goal_period,
                    goal_target,
                )
                st.success("Objetivo criado com sucesso.")
                st.rerun()
            except OSError as error:
                st.error(f"Não foi possível salvar o objetivo: {error}")

    if goals.empty:
        st.info("Ainda não há objetivos cadastrados.")
    else:
        progress = build_goal_progress(expenses, goals, contributions)
        savings_progress = progress[progress["tipo"] == GOAL_SAVINGS]
        spending_progress = progress[progress["tipo"] == GOAL_SPENDING]

        if not savings_progress.empty:
            st.markdown("#### Evolução da poupança")
            savings_goal_ids = savings_progress["id"].astype(int).tolist()
            savings_by_id = savings_progress.set_index("id")
            selected_savings_id = st.selectbox(
                "Acompanhar objetivo de poupança",
                savings_goal_ids,
                format_func=lambda goal_id: (
                    f"{savings_by_id.loc[goal_id, 'nome']} "
                    f"(prazo {savings_by_id.loc[goal_id, 'mes']})"
                ),
            )
            selected_goal = savings_by_id.loc[selected_savings_id]
            goal_contributions = contributions[
                contributions["meta_id"] == selected_savings_id
            ]

            target_period = pd.Period(selected_goal["mes"], freq="M")
            contribution_periods = goal_contributions["data"].dt.to_period("M").tolist()
            start_period = min(
                contribution_periods + [min(current_period, target_period)]
            )
            end_period = max(
                contribution_periods + [max(current_period, target_period)]
            )
            month_range = pd.period_range(start_period, end_period, freq="M")
            saved_by_month = (
                goal_contributions.assign(
                    mes=goal_contributions["data"].dt.to_period("M")
                )
                .groupby("mes")["valor"]
                .sum()
                .reindex(month_range, fill_value=0)
            )
            savings_evolution = pd.DataFrame(
                {
                    "Mês": month_range.strftime("%Y-%m"),
                    "Guardado acumulado": saved_by_month.cumsum().to_numpy(),
                    "Valor-alvo": float(selected_goal["valor_alvo"]),
                }
            )
            savings_chart = px.line(
                savings_evolution,
                x="Mês",
                y=["Guardado acumulado", "Valor-alvo"],
                markers=True,
                template=plot_template,
                color_discrete_map={
                    "Guardado acumulado": "#10b981",
                    "Valor-alvo": "#64748b",
                },
                labels={"value": "Valor (R$)", "variable": "Série"},
            )
            savings_chart.update_layout(
                yaxis_title="Valor guardado (R$)",
                legend_title_text="",
                margin={"t": 20, "b": 20},
            )
            savings_chart.update_traces(
                hovertemplate="%{x}<br>%{fullData.name}: R$ %{y:,.2f}<extra></extra>"
            )
            st.plotly_chart(savings_chart, width="stretch")

            savings_metrics = st.columns(3)
            savings_metrics[0].metric(
                "Guardado nesta meta",
                format_currency(float(selected_goal["valor_atual"])),
            )
            savings_metrics[1].metric(
                "Valor-alvo", format_currency(float(selected_goal["valor_alvo"]))
            )
            savings_metrics[2].metric(
                "Progresso", f"{float(selected_goal['percentual']):.1f}%"
            )
            remaining = float(selected_goal["restante"])
            if remaining > 0:
                st.caption(
                    f"Faltam {format_currency(remaining)} para alcançar este objetivo."
                )
            else:
                st.success("Objetivo de poupança alcançado.")

        if not spending_progress.empty:
            st.markdown("#### Acompanhamento dos limites de gastos")
            spending_chart_data = spending_progress.copy()
            spending_chart_data["Meta"] = (
                spending_chart_data["categoria"]
                + " · "
                + spending_chart_data["mes"]
            )
            spending_chart_data = spending_chart_data.melt(
                id_vars=["Meta"],
                value_vars=["valor_atual", "valor_alvo"],
                var_name="tipo",
                value_name="valor",
            )
            spending_chart_data["tipo"] = spending_chart_data["tipo"].map(
                {"valor_atual": "Gasto realizado", "valor_alvo": "Limite planejado"}
            )
            spending_chart = px.bar(
                spending_chart_data,
                x="valor",
                y="Meta",
                color="tipo",
                orientation="h",
                barmode="group",
                template=plot_template,
                color_discrete_map={
                    "Gasto realizado": "#f97316",
                    "Limite planejado": "#94a3b8",
                },
                labels={"valor": "Valor (R$)", "tipo": "Comparação"},
            )
            spending_chart.update_layout(
                xaxis_title="Valor (R$)",
                yaxis_title="",
                legend_title_text="",
                margin={"t": 20, "r": 20, "b": 20},
            )
            st.plotly_chart(spending_chart, width="stretch")

        st.markdown("#### Resumo dos objetivos")
        display_progress = progress.rename(
            columns={
                "id": "ID",
                "tipo": "Tipo",
                "nome": "Objetivo",
                "categoria": "Categoria",
                "mes": "Prazo",
                "valor_atual": "Acumulado",
                "valor_alvo": "Valor-alvo",
                "percentual": "Progresso (%)",
                "restante": "Falta",
                "status": "Situação",
            }
        )
        st.dataframe(
            display_progress[
                [
                    "ID",
                    "Tipo",
                    "Objetivo",
                    "Categoria",
                    "Prazo",
                    "Acumulado",
                    "Valor-alvo",
                    "Progresso (%)",
                    "Falta",
                    "Situação",
                ]
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", format="%d"),
                "Acumulado": st.column_config.NumberColumn(
                    "Acumulado", format="R$ %.2f"
                ),
                "Valor-alvo": st.column_config.NumberColumn(
                    "Valor-alvo", format="R$ %.2f"
                ),
                "Progresso (%)": st.column_config.NumberColumn(
                    "Progresso (%)", format="%.1f%%"
                ),
                "Falta": st.column_config.NumberColumn("Falta", format="R$ %.2f"),
            },
        )

        with st.form("delete_goal_form"):
            goal_ids = goals["id"].astype(int).tolist()
            selected_goal_id = st.selectbox("Remover meta pelo ID", goal_ids)
            delete_submitted = st.form_submit_button("Remover meta")

        if delete_submitted:
            has_contributions = (
                (contributions["meta_id"] == selected_goal_id).any()
            )
            selected_type = goals.loc[
                goals["id"] == selected_goal_id, "tipo"
            ].iloc[0]
            if selected_type == GOAL_SAVINGS and has_contributions:
                st.error(
                    "Não é possível remover um objetivo de poupança com aportes vinculados."
                )
            else:
                try:
                    save_records(records.loc[records["id"] != selected_goal_id])
                    st.success("Objetivo removido.")
                    st.rerun()
                except OSError as error:
                    st.error(f"Não foi possível remover o objetivo: {error}")
