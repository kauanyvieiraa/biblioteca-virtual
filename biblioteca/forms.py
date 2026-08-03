from django import forms
from django.contrib.auth.models import Group, User

from .models import Autor, Categoria, Livro, Emprestimo, Avaliacao


class BootstrapMixin:
    def aplicar(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                css = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input"
            else:
                css = "form-control"

            field.widget.attrs["class"] = css


class AutorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Autor
        fields = "__all__"
        widgets = {
            "data_nascimento": forms.DateInput(attrs={"type": "date"})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aplicar()


class CategoriaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Categoria
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aplicar()


class LivroForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Livro
        fields = "__all__"
        widgets = {
            "sinopse": forms.Textarea(attrs={"rows": 3})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aplicar()
        self.fields["isbn"].widget.attrs["data-mask"] = "isbn"


class EmprestimoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = [
            "leitor",
            "livro",
            "data_emprestimo",
            "data_prevista",
            "observacoes",
        ]
        widgets = {
            "data_emprestimo": forms.DateInput(attrs={"type": "date"}),
            "data_prevista": forms.DateInput(attrs={"type": "date"}),
            "observacoes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aplicar()

        self.fields["leitor"].queryset = User.objects.filter(
            is_active=True,
            is_superuser=False,
        ).exclude(
            groups__name__in=["Administrador", "Bibliotecário"]
        )

        self.fields["livro"].queryset = Livro.objects.filter(
            ativo=True,
            estoque_disponivel__gt=0,
        )


class AvaliacaoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Avaliacao
        fields = ["nota", "comentario"]
        widgets = {
            "comentario": forms.Textarea(attrs={"rows": 3})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aplicar()


class LeitorForm(BootstrapMixin, forms.ModelForm):
    senha = forms.CharField(
        label="Senha",
        required=False,
        widget=forms.PasswordInput,
        help_text="No cadastro, informe uma senha. Na edição, deixe vazio para manter a senha atual.",
    )

    confirmar_senha = forms.CharField(
        label="Confirmar senha",
        required=False,
        widget=forms.PasswordInput,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "is_active",
        ]
        labels = {
            "username": "Nome de usuário",
            "first_name": "Nome",
            "last_name": "Sobrenome",
            "email": "E-mail",
            "is_active": "Leitor ativo",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aplicar()

        self.fields["username"].help_text = (
            "Use letras, números e os caracteres @, ., +, - ou _."
        )

        if not self.instance.pk:
            self.fields["senha"].required = True
            self.fields["confirmar_senha"].required = True

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip()

        if email:
            consulta = User.objects.filter(email__iexact=email)

            if self.instance.pk:
                consulta = consulta.exclude(pk=self.instance.pk)

            if consulta.exists():
                raise forms.ValidationError(
                    "Já existe um usuário cadastrado com este e-mail."
                )

        return email

    def clean(self):
        dados = super().clean()

        senha = dados.get("senha")
        confirmar_senha = dados.get("confirmar_senha")

        if senha or confirmar_senha:
            if senha != confirmar_senha:
                self.add_error(
                    "confirmar_senha",
                    "As senhas informadas não são iguais.",
                )

            if senha and len(senha) < 6:
                self.add_error(
                    "senha",
                    "A senha deve possuir pelo menos 6 caracteres.",
                )

        return dados

    def save(self, commit=True):
        usuario = super().save(commit=False)

        usuario.is_staff = False
        usuario.is_superuser = False

        senha = self.cleaned_data.get("senha")

        if senha:
            usuario.set_password(senha)

        if commit:
            usuario.save()

            grupo_leitor, _ = Group.objects.get_or_create(name="Leitor")

            usuario.groups.remove(
                *Group.objects.filter(
                    name__in=["Administrador", "Bibliotecário"]
                )
            )

            usuario.groups.add(grupo_leitor)

        return usuario