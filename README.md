# Biblioteca Virtual

Sistema completo desenvolvido para o Projeto Prático de Interfaces para Web.

## Recursos
- Login e três perfis: Administrador, Bibliotecário e Leitor.
- Cadastros de autores, categorias e livros.
- Empréstimos com limite de 3 livros, baixa automática no estoque, devolução e multa de R$ 2,00 por dia.
- Reservas, avaliações, pesquisas, filtros e relatórios.
- Exportação CSV, dashboard, Bootstrap 5 e jQuery.
- Banco relacional SQLite, escolhido pela portabilidade acadêmica. Pode ser migrado para PostgreSQL.

## Como executar no Windows
1. Extraia a pasta e abra o PowerShell nela.
2. Execute `iniciar.bat`, ou manualmente:
```powershell
python -m venv venv
venv\Scriptsctivate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
3. Abra http://127.0.0.1:8000/

Usuários de demonstração:
- admin / admin123
- bibliotecario / biblioteca123
- leitor / leitor123
