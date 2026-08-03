from .permissions import eh_equipe

def permissoes(request):
    return {'equipe_global': eh_equipe(request.user)}
