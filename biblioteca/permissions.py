from django.contrib.auth.mixins import UserPassesTestMixin

def eh_equipe(user): return user.is_authenticated and (user.is_superuser or user.groups.filter(name__in=['Administrador','Bibliotecário']).exists())
class EquipeRequiredMixin(UserPassesTestMixin):
    def test_func(self): return eh_equipe(self.request.user)
