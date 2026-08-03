# PRD — Biblioteca Virtual

## 1. Objetivo
Disponibilizar um sistema web para organizar livros, autores, categorias, usuários, empréstimos, devoluções, reservas e avaliações, oferecendo controle de estoque e relatórios gerenciais.

## 1.1. Escopo do Projeto

O sistema permitirá o gerenciamento completo de uma biblioteca virtual, contemplando o cadastro de autores, categorias, livros e leitores, além do controle de empréstimos, devoluções, reservas e avaliações. Também disponibilizará consultas, filtros, indicadores e relatórios administrativos para apoiar a gestão do acervo.

## 2. Público-alvo
Bibliotecas escolares ou comunitárias, bibliotecários, administradores e leitores.

## 3. Perfis
- **Administrador:** acesso total e ao Django Admin.
- **Bibliotecário:** gerencia acervo, empréstimos, devoluções, reservas e relatórios.
- **Leitor:** consulta acervo, acompanha seus empréstimos, reserva e avalia livros.

## 4. Cadastros
Usuários, autores, categorias e livros. Livro contém ISBN, autor, categoria, editora, ano, estoque total/disponível, sinopse e situação.

## 5. Movimentações
### Empréstimo
Relaciona leitor, livro e funcionário responsável. Valida estoque, limite do leitor e atrasos; reduz o estoque automaticamente.
### Devolução
Atualiza empréstimo, calcula multa e devolve o exemplar ao estoque.
### Reserva
Relaciona leitor e livro; impede duplicidade ativa; é atendida quando o empréstimo correspondente é criado.
### Avaliação
Relaciona leitor e livro, com nota de 1 a 5 e comentário.

## 6. Cálculos
- Multa = dias de atraso × R$ 2,00.
- Estoque disponível = estoque anterior − empréstimos + devoluções.
- Média de avaliação = soma das notas ÷ quantidade de avaliações.

## 7. Relatórios e consultas
- Empréstimos por período e status;
- empréstimos atrasados e devolvidos;
- total de multas;
- inventário por livro;
- livros mais emprestados;
- exportação de empréstimos em CSV.

## 8. Pesquisa e filtros
Acervo por título, autor, ISBN, categoria e disponibilidade. Empréstimos por leitor, livro e status. Relatórios por data inicial e final.

## 9. Regras de negócio
- RN01: somente autenticados acessam o sistema.
- RN02: apenas equipe altera cadastros e registra movimentações.
- RN03: estoque não pode ficar negativo nem superar o total.
- RN04: máximo de 3 empréstimos ativos por leitor.
- RN05: leitor com atraso não recebe novo empréstimo.
- RN06: devolução prevista deve ser posterior ao empréstimo.
- RN07: multa diária de R$ 2,00 após o vencimento.
- RN08: uma reserva ativa por leitor/livro.
- RN09: devolução repõe o estoque uma única vez.
- RN10: ISBN e categoria são únicos.
- RN11: ano de publicação não pode ser futuro.
- RN12: toda movimentação registra usuário responsável e data.

## Validações

- Campos obrigatórios em todos os cadastros.
- ISBN único para cada livro.
- Categoria sem duplicidade.
- E-mail de usuário único.
- Senha com no mínimo 6 caracteres.
- Data prevista deve ser posterior à data do empréstimo.
- Estoque disponível nunca pode ser maior que o estoque total.
- Apenas usuários autenticados podem acessar o sistema.
- Apenas administradores e bibliotecários podem realizar movimentações.

## 10. Requisitos funcionais
- RF01 autenticar e encerrar sessão;
- RF02 gerenciar autores, categorias e livros;
- RF03 pesquisar e filtrar acervo;
- RF04 registrar empréstimo e atualizar estoque;
- RF05 registrar devolução e multa;
- RF06 reservar/cancelar livros;
- RF07 avaliar livros;
- RF08 consultar movimentações próprias;
- RF09 gerar relatórios e exportar CSV;
- RF10 mostrar indicadores no dashboard;
- RF11 aplicar permissões por perfil.

## 11. Requisitos não funcionais
- RNF01 interface responsiva e acessível;
- RNF02 Bootstrap 5 e jQuery obrigatórios;
- RNF03 back-end Django;
- RNF04 banco relacional;
- RNF05 proteção CSRF e autenticação segura;
- RNF06 consultas comuns em até 3 segundos em ambiente acadêmico;
- RNF07 compatibilidade com Chrome, Edge e Firefox atuais;
- RNF08 código versionado em Git;
- RNF09 mensagens claras de sucesso e erro;
- RNF10 dados persistentes e transações atômicas.

## 12. Casos de uso
- UC01 Entrar no sistema;
- UC02 Consultar acervo;
- UC03 Manter livro/autor/categoria;
- UC04 Registrar empréstimo;
- UC05 Registrar devolução;
- UC06 Reservar livro;
- UC07 Avaliar livro;
- UC08 Consultar relatórios;
- UC09 Exportar relatório.

## 13. Critérios de aceitação
- Empréstimo só é salvo com exemplar disponível e datas válidas;
- estoque reduz em 1 no empréstimo e aumenta em 1 na devolução;
- multa corresponde aos dias de atraso;
- leitor não vê dados de outros leitores;
- equipe consegue filtrar e exportar relatórios;
- interface funciona em celular e computador;
- projeto inicia com `iniciar.bat` após instalação do Python.
