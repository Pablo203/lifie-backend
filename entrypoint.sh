#!/bin/bash
echo "Migracja bazy danych..."
python manage.py migrate

echo "Zbieranie plików statycznych..."
python manage.py collectstatic

echo "Uruchamianie serwera django"
python manage.py runserver 0.0.0.0:8000