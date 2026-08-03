from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class Autor(models.Model):
    nome=models.CharField(max_length=150)
    nacionalidade=models.CharField(max_length=80,blank=True)
    data_nascimento=models.DateField(null=True,blank=True)
    def __str__(self): return self.nome
    class Meta: ordering=['nome']

class Categoria(models.Model):
    nome=models.CharField(max_length=100,unique=True)
    descricao=models.TextField(blank=True)
    def __str__(self): return self.nome
    class Meta: ordering=['nome']

class Livro(models.Model):
    titulo=models.CharField(max_length=200)
    isbn=models.CharField('ISBN',max_length=17,unique=True)
    autor=models.ForeignKey(Autor,on_delete=models.PROTECT,related_name='livros')
    categoria=models.ForeignKey(Categoria,on_delete=models.PROTECT,related_name='livros')
    editora=models.CharField(max_length=120,blank=True)
    ano_publicacao=models.PositiveIntegerField()
    estoque_total=models.PositiveIntegerField(default=1)
    estoque_disponivel=models.PositiveIntegerField(default=1)
    sinopse=models.TextField(blank=True)
    ativo=models.BooleanField(default=True)
    criado_em=models.DateTimeField(auto_now_add=True)
    def clean(self):
        if self.estoque_disponivel>self.estoque_total:
            raise ValidationError({'estoque_disponivel':'O estoque disponível não pode superar o estoque total.'})
        if self.ano_publicacao<1000 or self.ano_publicacao>timezone.now().year:
            raise ValidationError({'ano_publicacao':'Informe um ano de publicação válido.'})
    @property
    def disponivel(self): return self.ativo and self.estoque_disponivel>0
    def __str__(self): return self.titulo
    class Meta: ordering=['titulo']

class Emprestimo(models.Model):
    STATUS=[('ATIVO','Ativo'),('DEVOLVIDO','Devolvido'),('ATRASADO','Atrasado')]
    leitor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='emprestimos')
    livro=models.ForeignKey(Livro,on_delete=models.PROTECT,related_name='emprestimos')
    responsavel=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='emprestimos_registrados')
    data_emprestimo=models.DateField(default=timezone.localdate)
    data_prevista=models.DateField()
    data_devolucao=models.DateField(null=True,blank=True)
    status=models.CharField(max_length=10,choices=STATUS,default='ATIVO')
    multa=models.DecimalField(max_digits=8,decimal_places=2,default=0)
    observacoes=models.TextField(blank=True)
    criado_em=models.DateTimeField(auto_now_add=True)
    def clean(self):
        if self.data_prevista<=self.data_emprestimo:
            raise ValidationError({'data_prevista':'A devolução prevista deve ser posterior ao empréstimo.'})
        if self.data_devolucao and self.data_devolucao<self.data_emprestimo:
            raise ValidationError({'data_devolucao':'A devolução não pode ser anterior ao empréstimo.'})
        if not self.pk and self.livro_id and self.livro.estoque_disponivel<1:
            raise ValidationError({'livro':'Não há exemplar disponível.'})
        if not self.pk and self.leitor_id:
            ativos=Emprestimo.objects.filter(leitor=self.leitor,status__in=['ATIVO','ATRASADO']).count()
            if ativos>=3: raise ValidationError({'leitor':'O leitor já possui o limite de 3 empréstimos ativos.'})
            atrasados=Emprestimo.objects.filter(leitor=self.leitor,status='ATRASADO').exists()
            if atrasados: raise ValidationError({'leitor':'O leitor possui empréstimo atrasado.'})
    def atualizar_atraso(self):
        if self.status=='ATIVO' and self.data_prevista<timezone.localdate():
            self.status='ATRASADO'; self.save(update_fields=['status'])
    def calcular_multa(self, data=None):
        data=data or self.data_devolucao or timezone.localdate()
        dias=max(0,(data-self.data_prevista).days)
        return Decimal(dias)*Decimal('2.00')
    def __str__(self): return f'{self.leitor} - {self.livro}'
    class Meta: ordering=['-data_emprestimo','-id']

class Reserva(models.Model):
    STATUS=[('ATIVA','Ativa'),('ATENDIDA','Atendida'),('CANCELADA','Cancelada')]
    leitor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='reservas')
    livro=models.ForeignKey(Livro,on_delete=models.PROTECT,related_name='reservas')
    data_reserva=models.DateTimeField(auto_now_add=True)
    status=models.CharField(max_length=10,choices=STATUS,default='ATIVA')
    def clean(self):
        if not self.pk and self.leitor_id and self.livro_id and Reserva.objects.filter(leitor=self.leitor,livro=self.livro,status='ATIVA').exists():
            raise ValidationError('Já existe uma reserva ativa deste livro para o leitor.')
    def __str__(self): return f'{self.leitor} reservou {self.livro}'
    class Meta: ordering=['data_reserva']; constraints=[models.UniqueConstraint(fields=['leitor','livro'],condition=models.Q(status='ATIVA'),name='reserva_ativa_unica')]

class Avaliacao(models.Model):
    leitor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='avaliacoes')
    livro=models.ForeignKey(Livro,on_delete=models.CASCADE,related_name='avaliacoes')
    nota=models.PositiveSmallIntegerField(choices=[(i,str(i)) for i in range(1,6)])
    comentario=models.TextField(blank=True)
    criada_em=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.livro} - {self.nota}/5'
    class Meta: constraints=[models.UniqueConstraint(fields=['leitor','livro'],name='avaliacao_unica')]
