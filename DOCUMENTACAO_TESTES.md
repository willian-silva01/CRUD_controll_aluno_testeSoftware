# 📋 Documentação dos Testes — CRUD Alunos

> **Projeto:** CRUD de Alunos com Django  
> **Disciplina:** Teste de Software  
> **Total de testes:** 20  
> **Distribuição:** 5 Unitários | 8 Integração | 5 Sistema | 2 Performance

---

## 📊 Resumo da Cobertura

| Tipo de Teste | Arquivo | Qtd | Foco Principal |
|---|---|:---:|---|
| 🔬 Unitário | `test_models.py` | 5 | Modelo Alunos (criação, validação, persistência) |
| 🔗 Integração | `test_views.py` | 8 | Views + Formulários + Banco (requisições HTTP) |
| 🌐 Sistema | `test_system.py` | 5 | Fluxos completos encadeados (CRUD end-to-end) |
| ⚡ Performance | `test_performance.py` | 2 | Tempo de resposta e teste de carga |

---

## Como Executar

```bash
# Ativar ambiente virtual
.venv\Scripts\activate

# Rodar TODOS os 20 testes
python manage.py test app.tests --verbosity=2

# Rodar apenas um tipo específico
python manage.py test app.tests.test_models --verbosity=2
python manage.py test app.tests.test_views --verbosity=2
python manage.py test app.tests.test_system --verbosity=2
python manage.py test app.tests.test_performance --verbosity=2
```

---

## 🔬 TESTES UNITÁRIOS — `test_models.py`

Testes que verificam o modelo `Alunos` de forma **isolada**, sem envolver views, URLs ou templates.

---

### Teste 1 ✅ — Criar aluno com dados válidos

| Item | Detalhe |
|---|---|
| **Método** | `test_criar_aluno_com_dados_validos` |
| **Tipo** | Sucesso |
| **O que faz** | Cria um aluno com nome="Leonardo", serie=6, nota_final=8 e verifica que todos os campos foram salvos corretamente e que um ID (pk) foi gerado automaticamente pelo Django. |
| **O que verifica** | `assertEqual` para cada campo + `assertIsNotNone` para o pk. |

**💥 Como provocar falha:**
```python
# No teste, altere:
self.assertEqual(aluno.nome, "Leonardo")
# Para:
self.assertEqual(aluno.nome, "João")
# Resultado: AssertionError: 'Leonardo' != 'João'
```

---

### Teste 2 ❌ — Nome vazio deve ser rejeitado

| Item | Detalhe |
|---|---|
| **Método** | `test_falha_campo_nome_vazio` |
| **Tipo** | Falha esperada |
| **O que faz** | Cria um aluno com nome="" (vazio) e chama `full_clean()` para forçar a validação. O Django deve lançar `ValidationError`. |
| **O que verifica** | `assertRaises(ValidationError)` — confirma que a validação rejeitou o dado. |
| **Detalhe técnico** | O Django **não** valida automaticamente no `save()`. A validação ocorre via `full_clean()` ou pelo `ModelForm`. |

**💥 Como provocar falha:**
```python
# No teste, altere:
aluno = Alunos(nome="", serie=5, nota_final=8)
# Para:
aluno = Alunos(nome="João", serie=5, nota_final=8)
# Resultado: ValidationError not raised (nome válido não gera erro)
```

---

### Teste 3 ❌ — Buscar aluno inexistente

| Item | Detalhe |
|---|---|
| **Método** | `test_falha_buscar_aluno_inexistente` |
| **Tipo** | Falha esperada |
| **O que faz** | Tenta buscar um aluno com `pk=9999` (que não existe). O Django deve lançar `DoesNotExist`. |
| **O que verifica** | `assertRaises(Alunos.DoesNotExist)` — confirma que a exceção é lançada. |
| **Por que é importante** | As views usam `objects.get(pk=pk)`. Se o pk for inválido e não houver tratamento, o sistema retorna erro 500. |

**💥 Como provocar falha:**
```python
# Antes do assertRaises, adicione:
Alunos.objects.create(nome="Teste", serie=5, nota_final=7)
# E troque pk=9999 pelo pk=1 do aluno criado
# Resultado: DoesNotExist not raised (o aluno existe)
```

---

### Teste 4 ✅ — Atualizar apenas um campo

| Item | Detalhe |
|---|---|
| **Método** | `test_atualizar_campo_parcial` |
| **Tipo** | Sucesso |
| **O que faz** | Cria um aluno, altera **apenas o nome** para "Editado" e verifica que serie e nota_final permanecem inalterados. |
| **O que verifica** | `assertEqual` confirma que o campo editado mudou e os demais não. Usa `refresh_from_db()` para recarregar do banco. |

**💥 Como provocar falha:**
```python
# No teste, altere:
self.assertEqual(aluno.serie, 3)
# Para:
self.assertEqual(aluno.serie, 99)
# Resultado: AssertionError: 3 != 99
```

---

### Teste 5 ✅ — Criar alunos com mesmo nome (duplicatas)

| Item | Detalhe |
|---|---|
| **Método** | `test_criar_alunos_com_mesmo_nome` |
| **Tipo** | Sucesso |
| **O que faz** | Cria dois alunos com o mesmo nome "João Silva" e verifica que ambos são aceitos (o campo não tem `unique=True`). |
| **O que verifica** | `assertEqual(count, 2)` — confirma que dois registros com nome idêntico coexistem no banco. |

**💥 Como provocar falha:**
```python
# No models.py, altere:
nome = models.CharField(max_length=100)
# Para:
nome = models.CharField(max_length=100, unique=True)
# Rode migrações. O segundo create() lança IntegrityError.
```

---

## 🔗 TESTES DE INTEGRAÇÃO — `test_views.py`

Testes que verificam as **views** em conjunto com modelo, formulários e banco, simulando requisições HTTP (GET/POST).

---

### Teste 6 ✅ — Criar aluno via POST

| Item | Detalhe |
|---|---|
| **Método** | `test_criar_aluno_via_post` |
| **Tipo** | Sucesso |
| **O que faz** | Envia POST para `/create/` com dados válidos (nome='Felipe', serie=9, nota_final=9). Verifica redirecionamento 302 e que o aluno existe no banco. |
| **O que verifica** | `assertEqual(302)` + `objects.get(nome='Felipe')` + verificação dos campos. |

**💥 Como provocar falha:**
```python
# Na view create() em views.py, comente:
# form.save()
# O aluno NÃO será salvo → objects.get() lança DoesNotExist
```

---

### Teste 7 ✅ — Buscar aluno por nome

| Item | Detalhe |
|---|---|
| **Método** | `test_busca_aluno_por_nome` |
| **Tipo** | Sucesso |
| **O que faz** | Cria "Felipe" e "Gabriel". Busca por "Fel". Verifica que "Felipe" aparece e "Gabriel" não. |
| **O que verifica** | `assertContains` e `assertNotContains` — verifica o HTML renderizado pela view. |
| **Detalhe técnico** | Testa o filtro `nome__icontains` da view `home()`. |

**💥 Como provocar falha:**
```python
# Na view home(), troque:
alunos = Alunos.objects.filter(nome__icontains=search)
# Para:
alunos = Alunos.objects.filter(nome__exact=search)
# "Fel" não encontra "Felipe" (exact exige correspondência total)
```

---

### Teste 8 ❌ — Criar aluno sem nome (campo obrigatório)

| Item | Detalhe |
|---|---|
| **Método** | `test_falha_criar_aluno_sem_nome` |
| **Tipo** | Falha esperada |
| **O que faz** | Envia POST com nome="" e verifica que nenhum aluno foi criado no banco. |
| **O que verifica** | `assertEqual(count, 0)` — o ModelForm rejeita o formulário. |

**💥 Como provocar falha:**
```python
# Altere 'nome': '' para 'nome': 'Willian'
# O aluno será criado → count será 1, não 0
```

---

### Teste 9 ✅ — Acessar formulário de criação via GET

| Item | Detalhe |
|---|---|
| **Método** | `test_acessar_formulario_de_criacao` |
| **Tipo** | Sucesso |
| **O que faz** | Faz GET em `/form/` e verifica que a página carrega (HTTP 200) com "Cadastro" e "Salvar" no HTML. |
| **O que verifica** | `assertEqual(200)` + `assertContains` para confirmar que o template correto é renderizado. |

**💥 Como provocar falha:**
```python
# No template form.html, altere <h1>Cadastro</h1> para <h1>Registro</h1>
# assertContains(response, "Cadastro") vai FALHAR
```

---

### Teste 10 ✅ — Editar aluno via POST

| Item | Detalhe |
|---|---|
| **Método** | `test_editar_aluno_via_post` |
| **Tipo** | Sucesso |
| **O que faz** | Cria "Ana" (serie=4, nota=7). Envia POST para `/update/<pk>/` com novos dados. Verifica que os campos foram atualizados. |
| **O que verifica** | `assertEqual(302)` + `refresh_from_db()` + verificação dos novos valores. |

**💥 Como provocar falha:**
```python
# Na view update() em views.py, comente: form.save()
# Os dados NÃO serão salvos → refresh_from_db traz dados antigos
# assertEqual("Ana Clara") FALHA: 'Ana' != 'Ana Clara'
```

---

### Teste 11 ✅ — Deletar aluno via GET

| Item | Detalhe |
|---|---|
| **Método** | `test_deletar_aluno_via_get` |
| **Tipo** | Sucesso |
| **O que faz** | Cria "Pedro", confirma que existe, faz GET em `/delete/<pk>/`. Verifica remoção do banco. |
| **O que verifica** | `assertEqual(302)` + `assertEqual(count, 0)`. |

**💥 Como provocar falha:**
```python
# Na view delete() em views.py, comente: db.delete()
# O aluno NÃO será removido → count será 1, não 0
```

---

### Teste 12 ❌ — Visualizar aluno inexistente retorna 404

| Item | Detalhe |
|---|---|
| **Método** | `test_falha_visualizar_aluno_inexistente` |
| **Tipo** | Falha esperada |
| **O que faz** | Faz GET em `/view/9999/` (pk inexistente). Verifica que retorna HTTP 404. |
| **O que verifica** | `assertEqual(404)` — confirma que `get_object_or_404` está protegendo a view. |
| **Por que é importante** | Sem `get_object_or_404`, o sistema retornaria erro 500 (inaceitável em produção). |

**💥 Como provocar falha:**
```python
# Na view view(), troque get_object_or_404 por Alunos.objects.get(pk=pk)
# O get() lança DoesNotExist → HTTP 500 ao invés de 404
```

---

### Teste 13 ✅ — Busca vazia retorna todos os alunos

| Item | Detalhe |
|---|---|
| **Método** | `test_busca_vazia_retorna_todos` |
| **Tipo** | Sucesso |
| **O que faz** | Cria 3 alunos. Acessa a home **sem** parâmetro de busca. Verifica que todos aparecem. |
| **O que verifica** | `assertEqual(200)` + `assertContains` para cada aluno. |

**💥 Como provocar falha:**
```python
# Na view home(), troque Alunos.objects.all() por Alunos.objects.none()
# A home retorna lista vazia → assertContains falha
```

---

## 🌐 TESTES DE SISTEMA — `test_system.py`

Testes que simulam **fluxos completos** (end-to-end) encadeando múltiplas operações.

---

### Teste 14 ✅ — Ciclo CRUD completo (Create → Read → Update → Delete)

| Item | Detalhe |
|---|---|
| **Método** | `test_ciclo_crud_completo` |
| **Tipo** | Sucesso |
| **O que faz** | Executa as 4 operações CRUD em sequência: cadastra "Teste CRUD", visualiza (GET 200), edita para "CRUD Atualizado", e deleta. |
| **O que verifica** | Cada passo é validado: pk gerado, HTTP 200, nome atualizado, count == 0. |
| **Destaque** | Este é o teste **mais completo e importante** do projeto — demonstra o fluxo real do sistema. |

**💥 Como provocar falha (opção DELETE):**
```python
# Na view delete() em views.py, comente: db.delete()
# Passo 4 FALHA: AssertionError: 1 != 0
```

**💥 Como provocar falha (opção UPDATE):**
```python
# Na view update() em views.py, comente: form.save()
# Passo 3 FALHA: 'Teste CRUD' != 'CRUD Atualizado'
```

---

### Teste 15 ✅❌ — Falha no cadastro e recuperação

| Item | Detalhe |
|---|---|
| **Método** | `test_falha_cadastro_e_recuperacao` |
| **Tipo** | Falha + Sucesso (misto) |
| **O que faz** | **Passo 1:** Tenta cadastrar com nome="" → banco fica vazio. **Passo 2:** Cadastra com nome="Recuperado" → banco tem 1 aluno. |
| **O que verifica** | Dados inválidos são rejeitados (count==0), dados válidos são aceitos (count==1), aluno aparece na home. |

**💥 Como provocar falha:**
```python
# No Passo 2, altere 'nome': 'Recuperado' para 'nome': ''
# Ambos cadastros falham → count será 0, não 1
```

---

### Teste 16 ✅ — Cadastro em massa e verificação de listagem

| Item | Detalhe |
|---|---|
| **Método** | `test_cadastro_em_massa_e_listagem` |
| **Tipo** | Sucesso |
| **O que faz** | Cadastra 5 alunos via POST em loop. Verifica que todos existem no banco e aparecem na home (1ª página da paginação). |
| **O que verifica** | `assertEqual(count, 5)` + `assertContains` para cada nome. |
| **Detalhe técnico** | A paginação exibe 5 itens por página, então todos devem aparecer na página 1. |

**💥 Como provocar falha:**
```python
# Na view home(), altere Paginator(alunos, 5) para Paginator(alunos, 3)
# Apenas 3 alunos aparecem na página 1 → alunos 4 e 5 falham
```

---

### Teste 17 ❌ — Edição com dados inválidos NÃO altera registro

| Item | Detalhe |
|---|---|
| **Método** | `test_edicao_com_dados_invalidos_nao_altera` |
| **Tipo** | Falha esperada |
| **O que faz** | Cria "Marcos" (serie=6, nota=8). Tenta editar com nome="" via POST. Verifica que o registro original permanece inalterado. |
| **O que verifica** | `refresh_from_db()` + `assertEqual` confirmam que os dados antigos permanecem. |
| **Por que é importante** | Garante que edições com dados inválidos **não corrompem** registros existentes. |

**💥 Como provocar falha:**
```python
# Na view update(), remova o if form.is_valid():
# O form.save() será executado mesmo com dados inválidos
# assertEqual("Marcos") FALHA: '' != 'Marcos'
```

---

### Teste 18 ✅ — Exclusão de um aluno NÃO afeta os demais

| Item | Detalhe |
|---|---|
| **Método** | `test_exclusao_nao_afeta_demais_alunos` |
| **Tipo** | Sucesso |
| **O que faz** | Cria "Rosa", "Julio" e "Sandra". Deleta apenas "Julio". Verifica que "Rosa" e "Sandra" permanecem. |
| **O que verifica** | `assertEqual(count, 2)` + `assertTrue/assertFalse(exists)` para cada aluno. |
| **Por que é importante** | Garante que a exclusão é **cirúrgica** — apenas o registro selecionado é removido. |

**💥 Como provocar falha:**
```python
# Na view delete(), troque db.delete() por Alunos.objects.all().delete()
# TODOS os alunos são deletados → count será 0, não 2
```

---

## ⚡ TESTES DE PERFORMANCE — `test_performance.py`

Testes que verificam se o sistema responde **dentro de limites aceitáveis de tempo**.

---

### Teste 19 ✅ — Velocidade de resposta da home

| Item | Detalhe |
|---|---|
| **Método** | `test_velocidade_resposta_home` |
| **Tipo** | Sucesso (performance) |
| **O que faz** | Mede o tempo de resposta da home (banco vazio) e verifica que é menor que 2 segundos. |
| **O que verifica** | `assertLess(tempo, 2.0)` — a página deve carregar rapidamente. |

**💥 Como provocar falha:**
```python
# Altere: self.assertLess(tempo, 2.0)
# Para:   self.assertLess(tempo, 0.0001)
# Nenhuma página carrega em 0.1ms → FALHA garantida
```

---

### Teste 20 ✅ — Performance com 50 alunos (teste de carga)

| Item | Detalhe |
|---|---|
| **Método** | `test_performance_com_50_alunos` |
| **Tipo** | Sucesso (carga) |
| **O que faz** | Cria 50 alunos no banco e mede o tempo de resposta da home. Verifica que ainda é menor que 2 segundos. |
| **O que verifica** | `assertLess(tempo, 2.0)` — a paginação deve manter a performance estável. |
| **Por que é importante** | Consultas ao banco podem ficar lentas com muitos registros. A paginação (5 por página) deve manter a performance. |

**💥 Como provocar falha:**
```python
# Altere range(50) para range(5000) e mantenha o limite em 2.0s
# Se falhar, demonstra o limite de carga do sistema
```

---

## 📈 Distribuição por Tipo de Cenário

| Cenário | Quantidade | Testes |
|---|:---:|---|
| ✅ Sucesso | 13 | 1, 4, 5, 6, 7, 9, 10, 11, 13, 14, 16, 18, 19, 20 |
| ❌ Falha esperada | 5 | 2, 3, 8, 12, 17 |
| ✅❌ Misto (falha + recuperação) | 1 | 15 |
| ⚡ Performance | 2 | 19, 20 |

---

## 🏗️ Funcionalidades Cobertas

| Funcionalidade | Testes que Cobrem |
|---|---|
| **CREATE** (Cadastrar) | 1, 5, 6, 8, 14, 15, 16 |
| **READ** (Listar/Visualizar) | 7, 9, 12, 13, 14 |
| **UPDATE** (Editar) | 4, 10, 14, 17 |
| **DELETE** (Excluir) | 3, 11, 14, 18 |
| **Busca** (Filtro por nome) | 7, 13 |
| **Validação de dados** | 2, 8, 17 |
| **Performance** | 19, 20 |

---

## 🎯 Dicas para Apresentação

1. **Execute todos os testes** para mostrar que passam: `python manage.py test app.tests -v2`
2. **Escolha 2-3 testes para demonstrar falha** (sugestões: teste 11, 14 ou 17 — são visuais e explicáveis).
3. **Mostre a falha** comentando uma linha no `views.py` e rodando novamente.
4. **Restaure o código** e mostre que voltou a passar.
5. **Destaque o teste 14** — CRUD completo é o mais impactante para a plateia.
