#!/usr/bin/env bash
# Baixa o binário standalone do Tailwind 3.4 para bin/tailwindcss (sem Node).
# A versão fica fixada aqui: não atualize para a v4, que muda a config e as diretivas.
set -euo pipefail
cd "$(dirname "$0")/.."

VERSAO="${TAILWIND_VERSAO:-3.4.19}"

case "$(uname -s)" in
  Linux)  so=linux ;;
  Darwin) so=macos ;;
  *) echo "Sistema não suportado: $(uname -s)" >&2; exit 1 ;;
esac
case "$(uname -m)" in
  x86_64|amd64)  arq=x64 ;;
  arm64|aarch64) arq=arm64 ;;
  *) echo "Arquitetura não suportada: $(uname -m)" >&2; exit 1 ;;
esac

url="https://github.com/tailwindlabs/tailwindcss/releases/download/v${VERSAO}/tailwindcss-${so}-${arq}"
mkdir -p bin
echo "Baixando Tailwind v${VERSAO} (${so}-${arq})..."
curl -fsSL "$url" -o bin/tailwindcss
chmod +x bin/tailwindcss
./bin/tailwindcss --help | head -n 2
