from django.core.management.base import BaseCommand
from django.contrib.auth.models import User,Group
from biblioteca.models import Autor,Categoria,Livro
class Command(BaseCommand):
 help='Cria usuários e dados de demonstração.'
 def handle(self,*args,**opts):
  admin_g,_=Group.objects.get_or_create(name='Administrador'); bib_g,_=Group.objects.get_or_create(name='Bibliotecário'); leitor_g,_=Group.objects.get_or_create(name='Leitor')
  admin,created=User.objects.get_or_create(username='admin',defaults={'first_name':'Administrador','email':'admin@biblioteca.local','is_staff':True,'is_superuser':True}); admin.set_password('admin123'); admin.is_staff=True; admin.is_superuser=True; admin.save(); admin.groups.add(admin_g)
  bib,_=User.objects.get_or_create(username='bibliotecario',defaults={'first_name':'Ana','last_name':'Bibliotecária','email':'ana@biblioteca.local'}); bib.set_password('biblioteca123'); bib.save(); bib.groups.add(bib_g)
  leitor,_=User.objects.get_or_create(username='leitor',defaults={'first_name':'João','last_name':'Leitor','email':'joao@biblioteca.local'}); leitor.set_password('leitor123'); leitor.save(); leitor.groups.add(leitor_g)
  cat1,_=Categoria.objects.get_or_create(nome='Literatura Brasileira'); cat2,_=Categoria.objects.get_or_create(nome='Tecnologia')
  a1,_=Autor.objects.get_or_create(nome='Machado de Assis',defaults={'nacionalidade':'Brasileira'}); a2,_=Autor.objects.get_or_create(nome='Robert C. Martin',defaults={'nacionalidade':'Americana'})
  Livro.objects.get_or_create(isbn='978-85-359-0277-5',defaults={'titulo':'Dom Casmurro','autor':a1,'categoria':cat1,'editora':'Companhia das Letras','ano_publicacao':1899,'estoque_total':3,'estoque_disponivel':3,'sinopse':'Clássico da literatura brasileira narrado por Bentinho.'})
  Livro.objects.get_or_create(isbn='978-85-508-1462-5',defaults={'titulo':'Código Limpo','autor':a2,'categoria':cat2,'editora':'Alta Books','ano_publicacao':2008,'estoque_total':2,'estoque_disponivel':2,'sinopse':'Princípios e práticas para escrever código de qualidade.'})
  self.stdout.write(self.style.SUCCESS('Dados criados. Usuários: admin/admin123, bibliotecario/biblioteca123 e leitor/leitor123'))
