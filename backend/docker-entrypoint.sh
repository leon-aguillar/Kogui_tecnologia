#!/bin/sh
# Prepara o banco e só então inicia a API. Qualquer falha derruba o container (set -e),
# e o Compose o reinicia, em vez de subir uma API com banco incompleto.
set -e

echo "[entrypoint] Aplicando migrations..."
alembic upgrade head

echo "[entrypoint] Garantindo o usuário BackOffice inicial..."
python -m seed.criar_backoffice_inicial

if [ "${SEED_DEMO:-false}" = "true" ]; then
  echo "[entrypoint] Criando dados de demonstração..."
  python -m seed.criar_dados_demo
fi

echo "[entrypoint] Iniciando a API..."
exec "$@"
