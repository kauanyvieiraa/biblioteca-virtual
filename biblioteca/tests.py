from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Autor,Categoria,Livro,Emprestimo
class RegrasTest(TestCase):
 def setUp(self):
  self.u=User.objects.create_user('leitor',password='123'); self.r=User.objects.create_user('resp',password='123')
  a=Autor.objects.create(nome='Autor'); c=Categoria.objects.create(nome='Categoria'); self.l=Livro.objects.create(titulo='Livro',isbn='123',autor=a,categoria=c,ano_publicacao=2020,estoque_total=1,estoque_disponivel=1)
 def test_login_obrigatorio(self): self.assertEqual(self.client.get(reverse('dashboard')).status_code,302)
 def test_multa(self):
  e=Emprestimo(leitor=self.u,livro=self.l,responsavel=self.r,data_emprestimo=timezone.localdate()-timedelta(days=20),data_prevista=timezone.localdate()-timedelta(days=6)); self.assertEqual(e.calcular_multa(),12)
