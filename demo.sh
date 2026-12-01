#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

mkdir -p output

echo "=== Проверка окружения ==="

if ! command -v python >/dev/null 2>&1; then
    echo "Не найден python."
    echo "Установи: sudo pacman -S python"
    exit 1
fi

if ! command -v sqlite3 >/dev/null 2>&1; then
    echo "Не найден sqlite3."
    echo "Установи: sudo pacman -S sqlite"
    exit 1
fi

python --version
sqlite3 --version

echo ""
echo "=== Шаг 1. Инициализация базы данных ==="
python db.py init --force

echo ""
echo "=== Шаг 2. Демонстрация атак и защиты ==="
python attack_demo.py | tee output/attack_demo.txt

echo ""
echo "=== Шаг 3. Тесты защиты ==="
python test_protection.py | tee output/tests.txt
