# AGENTS.md — Biblioteca Virtual

## Título do Sistema

Biblioteca Virtual

## Objetivo Geral

Desenvolver um sistema web para gerenciamento de uma biblioteca, permitindo controlar autores, categorias, livros, leitores, empréstimos, devoluções, reservas, avaliações e relatórios administrativos.

## Objetivos Específicos

- Gerenciar o cadastro de livros, autores e categorias;
- Controlar empréstimos, devoluções e reservas;
- Automatizar o controle de estoque disponível;
- Calcular multas por atraso;
- Disponibilizar consultas e relatórios;
- Controlar permissões de acesso entre administrador, bibliotecário e leitor.

## Contexto
Sistema web para gestão de acervo, empréstimos, devoluções, reservas e avaliações de uma biblioteca. O agente deve consultar também o `PRD.md`.

## Tecnologias obrigatórias
- HTML5, CSS3, Bootstrap 5;
- JavaScript com jQuery;
- Python e Django;
- banco relacional SQLite (portátil para avaliação; PostgreSQL permitido em produção);
- Git/GitHub.

## Estrutura
- `config/`: configurações e URLs globais;
- `biblioteca/`: models, forms, views, URLs, regras e testes;
- `templates/`: interface;
- `static/`: CSS e jQuery;
- `biblioteca/migrations/`: versionamento do banco.

## Convenções
- Python conforme PEP 8;
- classes em PascalCase; funções/variáveis em snake_case;
- URLs, templates e campos em português sem acentos nos identificadores;
- regras críticas devem ser validadas no back-end, nunca apenas no JavaScript;
- movimentações de estoque devem usar `transaction.atomic()` e bloqueio `select_for_update()`;
- templates devem estender `base.html` e usar Bootstrap;
- exclusões históricas devem ser evitadas; preferir inativação ou mudança de status.

## Organização
- Models representam entidades e validações estruturais;
- Forms centralizam validações de entrada;
- Views coordenam requisições e transações;
- Templates não devem conter regras de negócio;
- Consultas devem usar `select_related`, `prefetch_related` e filtros adequados.

## Migrations
Após alterar modelos:
```bash
python manage.py makemigrations
python manage.py migrate
```
Nunca apagar migrations aplicadas sem justificativa.

## Testes
```bash
python manage.py test
```
Cobrir autenticação, permissões, limite de empréstimos, estoque, datas, multa, reserva duplicada e filtros.

## Commits
Usar Conventional Commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `style:`.
Exemplo: `feat: adiciona devolução com cálculo de multa`.

## Documentação e segurança
- Docstrings em serviços e regras complexas;
- segredos em `.env`, nunca no Git;
- CSRF em formulários;
- senhas somente pelo sistema de autenticação do Django;
- atualizar `README.md`, `AGENTS.md` e `PRD.md` quando o escopo mudar.
