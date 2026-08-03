from django.contrib import admin
from .models import Autor,Categoria,Livro,Emprestimo,Reserva,Avaliacao
for model in [Autor,Categoria,Livro,Emprestimo,Reserva,Avaliacao]: admin.site.register(model)
