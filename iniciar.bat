@echo off
if not exist venv python -m venv venv
call venv\Scriptsctivate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
start http://127.0.0.1:8000/
python manage.py runserver
pause
