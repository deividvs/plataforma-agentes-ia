"""Redefine a senha de uma conta existente, lendo a nova senha sem exibi-la."""

from __future__ import annotations

import argparse
import getpass
import os
import sys
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

env_file = Path(os.getenv("ENV_FILE", ".env"))
if not env_file.is_absolute():
    env_file = BACKEND_DIR / env_file
load_dotenv(env_file, override=False)

from backend.auth import hash_password, verify_password  # noqa: E402
from backend.db import SessionLocal  # noqa: E402
from backend.models import Client  # noqa: E402
from backend.services.company_access_control import normalize_account_email  # noqa: E402


MIN_PASSWORD_LENGTH = 12


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Redefine a senha de uma conta.")
    parser.add_argument("--email", required=True, help="E-mail da conta")
    args = parser.parse_args(argv)
    email = normalize_account_email(args.email.strip())

    try:
        password = getpass.getpass("Nova senha: ")
        if getpass.getpass("Confirme a nova senha: ") != password:
            print("Erro: as senhas não coincidem; nada foi alterado.", file=sys.stderr)
            return 1
    except (EOFError, KeyboardInterrupt):
        print("Operação cancelada.", file=sys.stderr)
        return 1
    if len(password) < MIN_PASSWORD_LENGTH:
        print(
            f"Erro: a senha precisa ter pelo menos {MIN_PASSWORD_LENGTH} caracteres.",
            file=sys.stderr,
        )
        return 1

    with SessionLocal() as db:
        with db.begin():
            client = db.query(Client).filter(Client.email == email).first()
            if client is None:
                print("Erro: conta não encontrada; nada foi alterado.", file=sys.stderr)
                return 1
            client.password = hash_password(password)
            # Encerra sessões abertas com a senha antiga.
            client.auth_token_version = (client.auth_token_version or 0) + 1
            stored_hash = client.password

    if not verify_password(password, stored_hash):
        print("Erro: a verificação da nova senha falhou.", file=sys.stderr)
        return 1
    print(f"Senha de {email} redefinida. A senha não foi exibida.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
