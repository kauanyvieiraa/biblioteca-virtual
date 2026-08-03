import csv
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    AutorForm,
    AvaliacaoForm,
    CategoriaForm,
    EmprestimoForm,
    LeitorForm,
    LivroForm,
)
from .models import Autor, Avaliacao, Categoria, Emprestimo, Livro, Reserva
from .permissions import eh_equipe


@login_required
def dashboard(request):
    emprestimos_vencidos = Emprestimo.objects.filter(
        status="ATIVO",
        data_prevista__lt=timezone.localdate(),
    )

    for emprestimo in emprestimos_vencidos:
        emprestimo.atualizar_atraso()

    contexto = {
        "livros": Livro.objects.filter(ativo=True).count(),
        "exemplares": Livro.objects.aggregate(
            total=Sum("estoque_disponivel")
        )["total"]
        or 0,
        "emprestimos_ativos": Emprestimo.objects.filter(
            status__in=["ATIVO", "ATRASADO"]
        ).count(),
        "atrasados": Emprestimo.objects.filter(
            status="ATRASADO"
        ).count(),
        "reservas": Reserva.objects.filter(
            status="ATIVA"
        ).count(),
        "leitores": _leitores().count(),
        "multas": Emprestimo.objects.aggregate(
            total=Sum("multa")
        )["total"]
        or 0,
        "mais_lidos": Livro.objects.annotate(
            total=Count("emprestimos")
        ).order_by("-total")[:5],
    }

    return render(
        request,
        "biblioteca/dashboard.html",
        contexto,
    )


def _crud(
    request,
    model,
    form_class,
    titulo,
    template="biblioteca/form.html",
    pk=None,
):
    objeto = get_object_or_404(model, pk=pk) if pk else None

    form = form_class(
        request.POST or None,
        instance=objeto,
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        messages.success(
            request,
            "Registro salvo com sucesso.",
        )

        return redirect(
            f"{model.__name__.lower()}_lista"
        )

    return render(
        request,
        template,
        {
            "form": form,
            "titulo": titulo,
        },
    )


def _leitores():
    return (
        User.objects.filter(is_superuser=False)
        .exclude(
            groups__name__in=[
                "Administrador",
                "Bibliotecário",
            ]
        )
        .distinct()
    )


@login_required
@user_passes_test(eh_equipe)
def autor_lista(request):
    autores = Autor.objects.all()

    pesquisa = request.GET.get("q", "").strip()

    if pesquisa:
        autores = autores.filter(
            Q(nome__icontains=pesquisa)
            | Q(nacionalidade__icontains=pesquisa)
        )

    return render(
        request,
        "biblioteca/cadastro_lista.html",
        {
            "objetos": autores,
            "titulo": "Autores",
            "tipo": "autor",
            "q": pesquisa,
        },
    )


@login_required
@user_passes_test(eh_equipe)
def autor_novo(request):
    return _crud(
        request,
        Autor,
        AutorForm,
        "Novo autor",
    )


@login_required
@user_passes_test(eh_equipe)
def autor_editar(request, pk):
    return _crud(
        request,
        Autor,
        AutorForm,
        "Editar autor",
        pk=pk,
    )


@login_required
@user_passes_test(eh_equipe)
def categoria_lista(request):
    categorias = Categoria.objects.all()

    pesquisa = request.GET.get("q", "").strip()

    if pesquisa:
        categorias = categorias.filter(
            Q(nome__icontains=pesquisa)
            | Q(descricao__icontains=pesquisa)
        )

    return render(
        request,
        "biblioteca/cadastro_lista.html",
        {
            "objetos": categorias,
            "titulo": "Categorias",
            "tipo": "categoria",
            "q": pesquisa,
        },
    )


@login_required
@user_passes_test(eh_equipe)
def categoria_nova(request):
    return _crud(
        request,
        Categoria,
        CategoriaForm,
        "Nova categoria",
    )


@login_required
@user_passes_test(eh_equipe)
def categoria_editar(request, pk):
    return _crud(
        request,
        Categoria,
        CategoriaForm,
        "Editar categoria",
        pk=pk,
    )


@login_required
def livro_lista(request):
    livros = (
        Livro.objects.select_related(
            "autor",
            "categoria",
        )
        .filter(ativo=True)
    )

    pesquisa = request.GET.get("q", "").strip()
    categoria = request.GET.get("categoria", "")
    disponibilidade = request.GET.get("disponivel", "")

    if pesquisa:
        livros = livros.filter(
            Q(titulo__icontains=pesquisa)
            | Q(isbn__icontains=pesquisa)
            | Q(autor__nome__icontains=pesquisa)
            | Q(editora__icontains=pesquisa)
        )

    if categoria:
        livros = livros.filter(
            categoria_id=categoria
        )

    if disponibilidade == "sim":
        livros = livros.filter(
            estoque_disponivel__gt=0
        )

    if disponibilidade == "nao":
        livros = livros.filter(
            estoque_disponivel=0
        )

    return render(
        request,
        "biblioteca/livro_lista.html",
        {
            "livros": livros,
            "categorias": Categoria.objects.all(),
            "q": pesquisa,
            "categoria_atual": categoria,
            "disponivel": disponibilidade,
        },
    )


@login_required
def livro_detalhe(request, pk):
    livro = get_object_or_404(
        Livro.objects.select_related(
            "autor",
            "categoria",
        ),
        pk=pk,
    )

    form = AvaliacaoForm(
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():
        Avaliacao.objects.update_or_create(
            leitor=request.user,
            livro=livro,
            defaults=form.cleaned_data,
        )

        messages.success(
            request,
            "Avaliação registrada com sucesso.",
        )

        return redirect(
            "livro_detalhe",
            pk=pk,
        )

    media = livro.avaliacoes.aggregate(
        media=Avg("nota")
    )["media"]

    return render(
        request,
        "biblioteca/livro_detalhe.html",
        {
            "livro": livro,
            "form": form,
            "media": media,
        },
    )


@login_required
@user_passes_test(eh_equipe)
def livro_novo(request):
    return _crud(
        request,
        Livro,
        LivroForm,
        "Novo livro",
    )


@login_required
@user_passes_test(eh_equipe)
def livro_editar(request, pk):
    return _crud(
        request,
        Livro,
        LivroForm,
        "Editar livro",
        pk=pk,
    )


@login_required
@user_passes_test(eh_equipe)
def livro_alterar_status(request, pk):
    livro = get_object_or_404(
        Livro,
        pk=pk,
    )

    if request.method == "POST":
        livro.ativo = not livro.ativo
        livro.save(
            update_fields=["ativo"]
        )

        if livro.ativo:
            mensagem = "Livro ativado com sucesso."
        else:
            mensagem = "Livro inativado com sucesso."

        messages.success(
            request,
            mensagem,
        )

    return redirect("livro_lista")


@login_required
@user_passes_test(eh_equipe)
def leitor_lista(request):
    leitores = _leitores()

    pesquisa = request.GET.get("q", "").strip()
    situacao = request.GET.get("situacao", "")

    if pesquisa:
        leitores = leitores.filter(
            Q(username__icontains=pesquisa)
            | Q(first_name__icontains=pesquisa)
            | Q(last_name__icontains=pesquisa)
            | Q(email__icontains=pesquisa)
        )

    if situacao == "ativo":
        leitores = leitores.filter(
            is_active=True
        )

    if situacao == "inativo":
        leitores = leitores.filter(
            is_active=False
        )

    leitores = leitores.order_by(
        "first_name",
        "last_name",
        "username",
    )

    return render(
        request,
        "biblioteca/leitor_lista.html",
        {
            "leitores": leitores,
            "q": pesquisa,
            "situacao": situacao,
        },
    )


@login_required
@user_passes_test(eh_equipe)
def leitor_novo(request):
    form = LeitorForm(
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():
        leitor = form.save()

        nome = (
            leitor.get_full_name()
            or leitor.username
        )

        messages.success(
            request,
            f'O leitor "{nome}" foi cadastrado com sucesso.',
        )

        return redirect("leitor_lista")

    return render(
        request,
        "biblioteca/form.html",
        {
            "form": form,
            "titulo": "Cadastrar leitor",
        },
    )


@login_required
@user_passes_test(eh_equipe)
def leitor_editar(request, pk):
    leitor = get_object_or_404(
        _leitores(),
        pk=pk,
    )

    form = LeitorForm(
        request.POST or None,
        instance=leitor,
    )

    if request.method == "POST" and form.is_valid():
        leitor = form.save()

        nome = (
            leitor.get_full_name()
            or leitor.username
        )

        messages.success(
            request,
            f'O leitor "{nome}" foi atualizado com sucesso.',
        )

        return redirect("leitor_lista")

    return render(
        request,
        "biblioteca/form.html",
        {
            "form": form,
            "titulo": "Editar leitor",
        },
    )


@login_required
@user_passes_test(eh_equipe)
def leitor_alterar_status(request, pk):
    leitor = get_object_or_404(
        _leitores(),
        pk=pk,
    )

    if request.method == "POST":
        leitor.is_active = not leitor.is_active
        leitor.save(
            update_fields=["is_active"]
        )

        if leitor.is_active:
            mensagem = "Leitor ativado com sucesso."
        else:
            mensagem = "Leitor desativado com sucesso."

        messages.success(
            request,
            mensagem,
        )

    return redirect("leitor_lista")


@login_required
@user_passes_test(eh_equipe)
def emprestimo_novo(request):
    form = EmprestimoForm(
        request.POST or None,
        initial={
            "data_emprestimo": timezone.localdate(),
            "data_prevista": (
                timezone.localdate()
                + timedelta(days=14)
            ),
        },
    )

    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                emprestimo = form.save(
                    commit=False
                )

                emprestimo.responsavel = request.user
                emprestimo.full_clean()
                emprestimo.save()

                livro = (
                    Livro.objects.select_for_update()
                    .get(
                        pk=emprestimo.livro_id
                    )
                )

                if livro.estoque_disponivel < 1:
                    raise ValidationError(
                        "Não há exemplar disponível."
                    )

                livro.estoque_disponivel -= 1

                livro.save(
                    update_fields=[
                        "estoque_disponivel"
                    ]
                )

                Reserva.objects.filter(
                    leitor=emprestimo.leitor,
                    livro=emprestimo.livro,
                    status="ATIVA",
                ).update(
                    status="ATENDIDA"
                )

        except ValidationError as erro:
            form.add_error(
                None,
                erro,
            )

        else:
            messages.success(
                request,
                "Empréstimo registrado com sucesso.",
            )

            return redirect(
                "emprestimo_lista"
            )

    return render(
        request,
        "biblioteca/form.html",
        {
            "form": form,
            "titulo": "Registrar empréstimo",
        },
    )


@login_required
def emprestimo_lista(request):
    emprestimos = Emprestimo.objects.select_related(
        "leitor",
        "livro",
        "responsavel",
    )

    if not eh_equipe(request.user):
        emprestimos = emprestimos.filter(
            leitor=request.user
        )

    status = request.GET.get(
        "status",
        "",
    )

    pesquisa = request.GET.get(
        "q",
        "",
    ).strip()

    inicio = request.GET.get(
        "inicio",
        "",
    )

    fim = request.GET.get(
        "fim",
        "",
    )

    if status:
        emprestimos = emprestimos.filter(
            status=status
        )

    if pesquisa:
        emprestimos = emprestimos.filter(
            Q(
                leitor__username__icontains=pesquisa
            )
            | Q(
                leitor__first_name__icontains=pesquisa
            )
            | Q(
                leitor__last_name__icontains=pesquisa
            )
            | Q(
                livro__titulo__icontains=pesquisa
            )
        )

    if inicio:
        emprestimos = emprestimos.filter(
            data_emprestimo__gte=inicio
        )

    if fim:
        emprestimos = emprestimos.filter(
            data_emprestimo__lte=fim
        )

    return render(
        request,
        "biblioteca/emprestimo_lista.html",
        {
            "emprestimos": emprestimos,
            "status": status,
            "q": pesquisa,
            "inicio": inicio,
            "fim": fim,
            "equipe": eh_equipe(request.user),
        },
    )


@login_required
@user_passes_test(eh_equipe)
def devolver(request, pk):
    emprestimo = get_object_or_404(
        Emprestimo,
        pk=pk,
    )

    if emprestimo.status == "DEVOLVIDO":
        messages.warning(
            request,
            "Este empréstimo já foi devolvido.",
        )

        return redirect(
            "emprestimo_lista"
        )

    if request.method == "POST":
        with transaction.atomic():
            emprestimo.data_devolucao = (
                timezone.localdate()
            )

            emprestimo.multa = (
                emprestimo.calcular_multa(
                    emprestimo.data_devolucao
                )
            )

            emprestimo.status = "DEVOLVIDO"
            emprestimo.save()

            livro = (
                Livro.objects.select_for_update()
                .get(
                    pk=emprestimo.livro_id
                )
            )

            livro.estoque_disponivel = min(
                livro.estoque_total,
                livro.estoque_disponivel + 1,
            )

            livro.save(
                update_fields=[
                    "estoque_disponivel"
                ]
            )

        messages.success(
            request,
            f"Devolução registrada. Multa: R$ {emprestimo.multa:.2f}",
        )

        return redirect(
            "emprestimo_lista"
        )

    return render(
        request,
        "biblioteca/confirmar.html",
        {
            "titulo": "Confirmar devolução",
            "texto": (
                f"{emprestimo.livro} — "
                f"{emprestimo.leitor}"
            ),
        },
    )


@login_required
def reservar(request, pk):
    livro = get_object_or_404(
        Livro,
        pk=pk,
        ativo=True,
    )

    if request.method == "POST":
        reserva = Reserva(
            leitor=request.user,
            livro=livro,
        )

        try:
            reserva.full_clean()
            reserva.save()

        except ValidationError as erro:
            messages.error(
                request,
                erro.messages[0],
            )

        else:
            messages.success(
                request,
                "Reserva realizada com sucesso.",
            )

    return redirect(
        "livro_detalhe",
        pk=pk,
    )


@login_required
def reserva_lista(request):
    reservas = Reserva.objects.select_related(
        "leitor",
        "livro",
    )

    if not eh_equipe(request.user):
        reservas = reservas.filter(
            leitor=request.user
        )

    status = request.GET.get(
        "status",
        "",
    )

    pesquisa = request.GET.get(
        "q",
        "",
    ).strip()

    if status:
        reservas = reservas.filter(
            status=status
        )

    if pesquisa:
        reservas = reservas.filter(
            Q(
                leitor__username__icontains=pesquisa
            )
            | Q(
                leitor__first_name__icontains=pesquisa
            )
            | Q(
                livro__titulo__icontains=pesquisa
            )
        )

    return render(
        request,
        "biblioteca/reserva_lista.html",
        {
            "reservas": reservas,
            "equipe": eh_equipe(request.user),
            "status": status,
            "q": pesquisa,
        },
    )


@login_required
def cancelar_reserva(request, pk):
    if eh_equipe(request.user):
        reservas = Reserva.objects.all()
    else:
        reservas = Reserva.objects.filter(
            leitor=request.user
        )

    reserva = get_object_or_404(
        reservas,
        pk=pk,
        status="ATIVA",
    )

    if request.method == "POST":
        reserva.status = "CANCELADA"

        reserva.save(
            update_fields=["status"]
        )

        messages.success(
            request,
            "Reserva cancelada com sucesso.",
        )

    return redirect(
        "reserva_lista"
    )


@login_required
@user_passes_test(eh_equipe)
def relatorios(request):
    inicio = request.GET.get(
        "inicio",
        "",
    )

    fim = request.GET.get(
        "fim",
        "",
    )

    status = request.GET.get(
        "status",
        "",
    )

    leitor = request.GET.get(
        "leitor",
        "",
    )

    livro = request.GET.get(
        "livro",
        "",
    )

    categoria = request.GET.get(
        "categoria",
        "",
    )

    emprestimos = (
        Emprestimo.objects.select_related(
            "livro",
            "livro__categoria",
            "leitor",
            "responsavel",
        )
    )

    if inicio:
        emprestimos = emprestimos.filter(
            data_emprestimo__gte=inicio
        )

    if fim:
        emprestimos = emprestimos.filter(
            data_emprestimo__lte=fim
        )

    if status:
        emprestimos = emprestimos.filter(
            status=status
        )

    if leitor:
        emprestimos = emprestimos.filter(
            leitor_id=leitor
        )

    if livro:
        emprestimos = emprestimos.filter(
            livro_id=livro
        )

    if categoria:
        emprestimos = emprestimos.filter(
            livro__categoria_id=categoria
        )

    contexto = {
        "emprestimos": emprestimos[:100],
        "total": emprestimos.count(),
        "devolvidos": emprestimos.filter(
            status="DEVOLVIDO"
        ).count(),
        "atrasados": emprestimos.filter(
            status="ATRASADO"
        ).count(),
        "multas": emprestimos.aggregate(
            total=Sum("multa")
        )["total"]
        or 0,
        "inventario": (
            Livro.objects.select_related(
                "autor",
                "categoria",
            )
        ),
        "populares": Livro.objects.annotate(
            quantidade=Count(
                "emprestimos"
            )
        ).order_by(
            "-quantidade"
        )[:10],
        "leitores": _leitores(),
        "livros": Livro.objects.filter(
            ativo=True
        ),
        "categorias": Categoria.objects.all(),
        "inicio": inicio,
        "fim": fim,
        "status": status,
        "leitor_atual": leitor,
        "livro_atual": livro,
        "categoria_atual": categoria,
    }

    return render(
        request,
        "biblioteca/relatorios.html",
        contexto,
    )


@login_required
@user_passes_test(eh_equipe)
def relatorio_csv(request):
    response = HttpResponse(
        content_type=(
            "text/csv; charset=utf-8"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="emprestimos.csv"'
    )

    response.write("\ufeff")

    escritor = csv.writer(
        response,
        delimiter=";",
    )

    escritor.writerow(
        [
            "Leitor",
            "Livro",
            "Empréstimo",
            "Prevista",
            "Devolução",
            "Status",
            "Multa",
            "Responsável",
        ]
    )

    emprestimos = (
        Emprestimo.objects.select_related(
            "leitor",
            "livro",
            "responsavel",
        )
    )

    for emprestimo in emprestimos:
        escritor.writerow(
            [
                (
                    emprestimo.leitor.get_full_name()
                    or emprestimo.leitor.username
                ),
                emprestimo.livro.titulo,
                emprestimo.data_emprestimo,
                emprestimo.data_prevista,
                emprestimo.data_devolucao
                or "",
                emprestimo.get_status_display(),
                emprestimo.multa,
                (
                    emprestimo.responsavel.get_full_name()
                    or emprestimo.responsavel.username
                ),
            ]
        )

    return response