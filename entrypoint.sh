#!/bin/bash
echo "Migracja bazy danych..."
python manage.py migrate

echo "Uruchamianie serwera django"
python manage.py runserver 0.0.0.0:8000