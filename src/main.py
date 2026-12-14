import sys
from pathlib import Path

# Garante que a raiz do projeto esteja no sys.path ao executar `python src/main.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import get_connection, init_db
from src.repository import create_asset, create_incident, list_assets, resolve_incident


def list_incidents() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                i.id,
                i.title,
                i.severity,
                i.status,
                i.opened_at,
                i.resolved_at,
                a.asset_tag,
                a.name AS asset_name
            FROM incidents i
            LEFT JOIN assets a ON i.asset_id = a.id
            ORDER BY i.id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def print_menu() -> None:
    print("\n=== IT-Asset & Incident Manager ===")
    print("1. Registar ativo de TI")
    print("2. Listar ativos de TI")
    print("3. Abrir incidente")
    print("4. Listar incidentes")
    print("5. Resolver incidente")
    print("0. Sair")


def handle_create_asset() -> None:
    asset_tag = input("Etiqueta / Património (ex.: NB-001): ").strip()
    name = input("Nome do ativo (ex.: Dell Latitude 5420): ").strip()
    category = input("Categoria (ex.: Notebook, Servidor, Rede): ").strip()
    assigned_to = input("Responsável / Utilizador (opcional): ").strip() or None

    if not asset_tag or not name or not category:
        print("Etiqueta, nome e categoria são obrigatórios.")
        return

    try:
        asset_id = create_asset(asset_tag, name, category, assigned_to)
        print(f"Ativo registado com sucesso (ID: {asset_id}).")
    except Exception as exc:
        print(f"Erro ao registar ativo: {exc}")


def handle_list_assets() -> None:
    assets = list_assets()
    if not assets:
        print("Nenhum ativo registado.")
        return

    print("\n--- Ativos de TI ---")
    for asset in assets:
        print(
            f"[{asset['id']}] {asset['asset_tag']} | {asset['name']} | "
            f"Categoria: {asset['category']} | Estado: {asset['status']} | "
            f"Responsável: {asset['assigned_to'] or 'Não atribuído'}"
        )


def handle_create_incident() -> None:
    title = input("Título do incidente: ").strip()
    description = input("Descrição do problema: ").strip()
    severity = input("Severidade (low, medium, high, critical) [medium]: ").strip().lower() or "medium"
    asset_id_raw = input("ID do ativo afetado (opcional, Enter para nenhum): ").strip()

    if not title or not description:
        print("Título e descrição são obrigatórios.")
        return

    asset_id = None
    if asset_id_raw:
        if not asset_id_raw.isdigit():
            print("O ID do ativo deve ser um número inteiro.")
            return
        asset_id = int(asset_id_raw)

    try:
        incident_id = create_incident(title, description, severity, asset_id)
        print(f"Incidente aberto com sucesso (ID: {incident_id}).")
    except Exception as exc:
        print(f"Erro ao abrir incidente: {exc}")


def handle_list_incidents() -> None:
    incidents = list_incidents()
    if not incidents:
        print("Nenhum incidente registado.")
        return

    print("\n--- Incidentes ---")
    for inc in incidents:
        asset_info = f"{inc['asset_tag']} ({inc['asset_name']})" if inc["asset_tag"] else "Sem ativo associado"
        print(
            f"[{inc['id']}] {inc['title']} | Severidade: {inc['severity']} | "
            f"Estado: {inc['status']} | Ativo: {asset_info}"
        )


def handle_resolve_incident() -> None:
    inc_id_raw = input("ID do incidente a resolver: ").strip()
    if not inc_id_raw.isdigit():
        print("Introduz um ID numérico válido.")
        return

    updated = resolve_incident(int(inc_id_raw))
    if updated:
        print("Incidente marcado como resolvido.")
    else:
        print("Incidente não encontrado.")


def run() -> None:
    init_db()
    actions = {
        "1": handle_create_asset,
        "2": handle_list_assets,
        "3": handle_create_incident,
        "4": handle_list_incidents,
        "5": handle_resolve_incident,
    }

    while True:
        print_menu()
        choice = input("Escolhe uma opção: ").strip()
        if choice == "0":
            print("A sair...")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    run()