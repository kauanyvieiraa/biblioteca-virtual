from django.urls import path
from . import views

urlpatterns = [

    path("", views.dashboard, name="dashboard"),

    # AUTORES
    path("autores/", views.autor_lista, name="autor_lista"),
    path("autores/novo/", views.autor_novo, name="autor_novo"),
    path("autores/<int:pk>/editar/", views.autor_editar, name="autor_editar"),

    # CATEGORIAS
    path("categorias/", views.categoria_lista, name="categoria_lista"),
    path("categorias/nova/", views.categoria_nova, name="categoria_nova"),
    path("categorias/<int:pk>/editar/", views.categoria_editar, name="categoria_editar"),

    # LIVROS
    path("livros/", views.livro_lista, name="livro_lista"),
    path("livros/novo/", views.livro_novo, name="livro_novo"),
    path("livros/<int:pk>/", views.livro_detalhe, name="livro_detalhe"),
    path("livros/<int:pk>/editar/", views.livro_editar, name="livro_editar"),
    path("livros/<int:pk>/status/", views.livro_alterar_status, name="livro_status"),

    # LEITORES
    path("leitores/", views.leitor_lista, name="leitor_lista"),
    path("leitores/novo/", views.leitor_novo, name="leitor_novo"),
    path("leitores/<int:pk>/editar/", views.leitor_editar, name="leitor_editar"),
    path("leitores/<int:pk>/status/", views.leitor_alterar_status, name="leitor_status"),

    # EMPRÉSTIMOS
    path("emprestimos/", views.emprestimo_lista, name="emprestimo_lista"),
    path("emprestimos/novo/", views.emprestimo_novo, name="emprestimo_novo"),
    path("emprestimos/<int:pk>/devolver/", views.devolver, name="devolver"),

    # RESERVAS
    path("reservas/", views.reserva_lista, name="reserva_lista"),
    path("livros/<int:pk>/reservar/", views.reservar, name="reservar"),
    path("reservas/<int:pk>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),

    # RELATÓRIOS
    path("relatorios/", views.relatorios, name="relatorios"),
    path("relatorios/csv/", views.relatorio_csv, name="relatorio_csv"),
]