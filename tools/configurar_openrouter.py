"""Cadastra (ou remove) a chave OpenRouter da empresa.

Com a chave salva e válida, os agentes passam a chamar os modelos pelo
OpenRouter (ex.: gpt-5.6-sol -> openai/gpt-5.6-sol). A chave OpenAI continua
necessária para a base de conhecimento, transcrição e validação dos modelos.

Uso:
    .venv/bin/python tools/configurar_openrouter.py --email conta@exemplo.com
    .venv/bin/python tools/configurar_openrouter.py --email conta@exemplo.com --remover
"""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / "backend" / ".env", override=False)

from backend.db import SessionLocal  # noqa: E402
from backend.models import Client  # noqa: E402
from backend.services import ai_provider_service as service  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cadastra ou remove a chave OpenRouter da empresa.")
    parser.add_argument("--email", required=True, help="E-mail da conta dona da empresa")
    parser.add_argument("--remover", action="store_true", help="Remove a chave e volta a usar a OpenAI direto")
    args = parser.parse_args(argv)

    with SessionLocal() as db:
        account = db.query(Client).filter(Client.email == args.email.strip().lower()).first()
        if account is None or not account.company_id:
            print("Erro: conta não encontrada ou sem empresa.", file=sys.stderr)
            return 1
        company_id = int(account.company_id)

        if args.remover:
            with db.begin_nested():
                removed = service.remove_company_openrouter_api_key(db, company_id)
            db.commit()
            print("Chave OpenRouter removida; os agentes voltam a usar a OpenAI direto."
                  if removed else "Nenhuma chave OpenRouter cadastrada.")
            return 0

        try:
            api_key = getpass.getpass("Chave OpenRouter (não aparece ao digitar): ")
        except (EOFError, KeyboardInterrupt):
            print("Operação cancelada.", file=sys.stderr)
            return 1

        try:
            credential = service.configure_company_openrouter_api_key(db, company_id, api_key)
            db.commit()
        except service.AIProviderCredentialError as exc:
            db.rollback()
            print(f"Erro: {exc}", file=sys.stderr)
            return 1

        print("Chave OpenRouter validada e salva (criptografada).")
        print("Modelos disponíveis pelo OpenRouter: " + ", ".join(credential.available_models))
        print("Os agentes desta empresa agora usam o OpenRouter a partir da próxima mensagem.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
