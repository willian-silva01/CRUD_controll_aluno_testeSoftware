"""
=============================================================================
TESTES DE INTEGRAÇÃO - Views do Sistema
=============================================================================
Tipo de Teste: INTEGRAÇÃO
Objetivo: Verificar que as views (controladores) funcionam corretamente
          em conjunto com o modelo, formulários e banco de dados.
          Diferente do teste unitário, aqui simulamos requisições HTTP
          reais (GET e POST) usando o Client do Django.

Quantidade de testes: 8
  1. Criar aluno via POST e verificar persistência (SUCESSO)
  2. Buscar aluno por nome na home (SUCESSO)
  3. Criar aluno com dados inválidos — sem nome (FALHA esperada)
  4. Acessar formulário de criação via GET (SUCESSO)
  5. Editar aluno via POST e verificar atualização (SUCESSO)
  6. Deletar aluno e verificar remoção (SUCESSO)
  7. Visualizar aluno inexistente retorna 404 (FALHA esperada)
  8. Busca vazia retorna todos os alunos (SUCESSO)
=============================================================================
"""
from django.test import TestCase, Client
from django.urls import reverse
from app.models import Alunos


class TestViews(TestCase):

    def setUp(self):
        """
        Método executado ANTES de cada teste.
        Cria o Client HTTP (simulador de navegador) que usaremos
        para fazer requisições GET e POST às views.
        """
        self.client = Client()

    # -----------------------------------------------------------------
    # TESTE 1 — SUCESSO: Criar aluno via POST e verificar no banco
    # -----------------------------------------------------------------
    def test_criar_aluno_via_post(self):
        """
        =====================================================================
        OBJETIVO:
            Simular o envio de um formulário de cadastro (POST) e verificar
            que o aluno foi criado corretamente no banco de dados.

        PASSO A PASSO DO TESTE:
            1. Envia uma requisição POST para a URL 'create' com dados válidos.
            2. Verifica que a resposta é um redirecionamento (HTTP 302),
               indicando que a view criou o aluno e redirecionou para a home.
            3. Busca o aluno no banco pelo nome 'Felipe'.
            4. Verifica que os campos serie e nota_final estão corretos.

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - A URL /create/ está acessível e funcional.
            - O ModelForm valida os dados corretamente.
            - O form.save() persiste os dados no banco SQLite.
            - O redirect('home') funciona após o cadastro.

        RESULTADO ESPERADO:
            ✅ HTTP 302 (redirecionamento após criação).
            ✅ Aluno "Felipe" existe no banco com serie=9 e nota_final=9.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → OPÇÃO A (alterar o teste):
           Linha: self.assertEqual(aluno.serie, 9)
           Altere 9 para 5. O teste FALHA com: 9 != 5
           Reverta para 9 → teste PASSA.

        → OPÇÃO B (alterar a view em views.py):
           No arquivo views.py, na função create():
           Comente a linha: form.save()
           O aluno NÃO será salvo, e a busca objects.get() vai
           lançar DoesNotExist, fazendo o teste FALHAR.
           Descomente form.save() → teste PASSA.
        =====================================================================
        """
        # Simula o envio do formulário
        response = self.client.post(reverse('create'), {
            'nome': 'Felipe',
            'serie': 9,
            'nota_final': 9
        })

        # Verifica que houve redirecionamento após criação
        self.assertEqual(response.status_code, 302)

        # Busca o aluno no banco e verifica os dados
        aluno = Alunos.objects.get(nome='Felipe')
        self.assertEqual(aluno.serie, 9)
        self.assertEqual(aluno.nota_final, 9)

    # -----------------------------------------------------------------
    # TESTE 2 — SUCESSO: Buscar aluno na home por nome
    # -----------------------------------------------------------------
    def test_busca_aluno_por_nome(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que a funcionalidade de busca na página home funciona
            corretamente, retornando apenas alunos cujo nome contém o
            texto pesquisado.

        PASSO A PASSO DO TESTE:
            1. Cria dois alunos: "Felipe" e "Gabriel".
            2. Faz uma requisição GET para a home com o parâmetro search='Fel'.
            3. Verifica que "Felipe" aparece no HTML da resposta.
            4. Verifica que "Gabriel" NÃO aparece no HTML da resposta.

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - O parâmetro GET 'search' é lido pela view home().
            - O filtro nome__icontains filtra corretamente.
            - O template index.html renderiza apenas os resultados filtrados.

        RESULTADO ESPERADO:
            ✅ "Felipe" aparece na resposta (contém "Fel").
            ✅ "Gabriel" NÃO aparece na resposta (não contém "Fel").

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Linha: self.assertContains(response, "Felipe")
        → Altere "Felipe" para "Gabriel"
        → O teste FALHA pois "Gabriel" foi filtrado e não aparece
           na resposta da busca por "Fel".
        → Reverta para "Felipe" → teste PASSA.

        → OPÇÃO B (alterar a view em views.py):
           Na view home(), troque nome__icontains por nome__exact.
           A busca por "Fel" não vai encontrar "Felipe" (pois
           exact exige correspondência total), fazendo o teste FALHAR.
           Reverta para icontains → teste PASSA.
        =====================================================================
        """
        # Cria os alunos no banco
        Alunos.objects.create(nome="Felipe", serie=9, nota_final=9)
        Alunos.objects.create(nome="Gabriel", serie=8, nota_final=6)

        # Faz a busca por "Fel"
        response = self.client.get(reverse('home'), {'search': 'Fel'})

        # Verifica que apenas Felipe aparece
        self.assertContains(response, "Felipe")
        self.assertNotContains(response, "Gabriel")

    # -----------------------------------------------------------------
    # TESTE 3 — FALHA ESPERADA: Criar aluno sem nome (campo obrigatório)
    # -----------------------------------------------------------------
    def test_falha_criar_aluno_sem_nome(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que o sistema NÃO permite cadastrar um aluno sem nome.
            O ModelForm deve rejeitar o formulário e nenhum registro deve
            ser salvo no banco.

        PASSO A PASSO DO TESTE:
            1. Envia POST para 'create' com nome="" (vazio).
            2. Verifica que NENHUM aluno foi criado no banco (count == 0).

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - O ModelForm (AlunosForm) valida que 'nome' é obrigatório.
            - form.is_valid() retorna False para nome vazio.
            - Dentro do if, o form.save() NÃO é executado.

        RESULTADO ESPERADO:
            ✅ Nenhum aluno é criado no banco (count == 0).

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Linha: 'nome': ''
        → Altere '' para 'Willian' (um nome válido)
        → O aluno SERÁ criado, e o assertEqual count == 0 vai FALHAR
           com: 1 != 0
        → Isso demonstra que com dados válidos, o aluno é salvo.
        → Reverta para '' → teste PASSA.
        =====================================================================
        """
        self.client.post(reverse('create'), {
            'nome': '',
            'serie': 5,
            'nota_final': 7
        })

        # Nenhum aluno deve ter sido criado
        self.assertEqual(Alunos.objects.count(), 0)

    # -----------------------------------------------------------------
    # TESTE 4 — SUCESSO: Acessar formulário de criação via GET
    # -----------------------------------------------------------------
    def test_acessar_formulario_de_criacao(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que a página do formulário de cadastro está acessível
            via requisição GET e que o template correto é renderizado.

        PASSO A PASSO DO TESTE:
            1. Faz uma requisição GET para a URL 'form'.
            2. Verifica que o status HTTP é 200 (OK).
            3. Verifica que o HTML contém a palavra "Cadastro" (título da
               página no template form.html).
            4. Verifica que o HTML contém o botão "Salvar".

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - A rota /form/ está configurada corretamente no urls.py.
            - A view form() retorna o template form.html.
            - O template renderiza o conteúdo esperado.

        RESULTADO ESPERADO:
            ✅ HTTP 200 (página carregou com sucesso).
            ✅ "Cadastro" aparece no HTML (título da página).
            ✅ "Salvar" aparece no HTML (botão de submit).

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → No template form.html, altere <h1>Cadastro</h1> para
           <h1>Registro</h1>.
        → O assertContains(response, "Cadastro") vai FALHAR.
        → Reverta o template → teste PASSA.
        =====================================================================
        """
        response = self.client.get(reverse('form'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cadastro")
        self.assertContains(response, "Salvar")

    # -----------------------------------------------------------------
    # TESTE 5 — SUCESSO: Editar aluno via POST e verificar atualização
    # -----------------------------------------------------------------
    def test_editar_aluno_via_post(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que a view de atualização (update) altera os dados
            de um aluno existente corretamente no banco de dados.

        PASSO A PASSO DO TESTE:
            1. Cria um aluno "Ana" com serie=4 e nota_final=7.
            2. Envia POST para a URL 'update' com novos dados:
               nome="Ana Clara", serie=5, nota_final=9.
            3. Recarrega o aluno do banco (refresh_from_db).
            4. Verifica que todos os campos foram atualizados.
            5. Verifica que o redirecionamento (302) ocorreu.

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - A view update() recebe o POST e atualiza o registro.
            - O ModelForm valida os novos dados.
            - form.save() persiste as alterações no banco.
            - O redirect('home') funciona após a edição.

        RESULTADO ESPERADO:
            ✅ HTTP 302 (redirecionamento após edição).
            ✅ nome == "Ana Clara", serie == 5, nota_final == 9.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view update() em views.py, comente: form.save()
        → O POST será recebido, mas os dados NÃO serão salvos.
        → O refresh_from_db vai trazer os dados ANTIGOS.
        → assertEqual("Ana Clara") vai FALHAR: 'Ana' != 'Ana Clara'.
        → Descomente form.save() → teste PASSA.
        =====================================================================
        """
        aluno = Alunos.objects.create(nome="Ana", serie=4, nota_final=7)

        response = self.client.post(reverse('update', args=[aluno.pk]), {
            'nome': 'Ana Clara',
            'serie': 5,
            'nota_final': 9
        })

        self.assertEqual(response.status_code, 302)

        aluno.refresh_from_db()
        self.assertEqual(aluno.nome, "Ana Clara")
        self.assertEqual(aluno.serie, 5)
        self.assertEqual(aluno.nota_final, 9)

    # -----------------------------------------------------------------
    # TESTE 6 — SUCESSO: Deletar aluno e verificar remoção
    # -----------------------------------------------------------------
    def test_deletar_aluno_via_get(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que a view delete() remove o aluno do banco de dados
            e redireciona para a home.

        PASSO A PASSO DO TESTE:
            1. Cria um aluno "Pedro" no banco.
            2. Confirma que existe 1 aluno no banco.
            3. Faz GET em /delete/<pk>/ para deletar.
            4. Verifica o redirecionamento (302).
            5. Verifica que não existe mais nenhum aluno no banco (count == 0).

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - A view delete() busca o aluno pelo pk.
            - O método db.delete() remove o registro.
            - O redirect('home') funciona após a exclusão.

        RESULTADO ESPERADO:
            ✅ HTTP 302 (redirecionamento após deleção).
            ✅ Banco de dados fica vazio (count == 0).

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view delete() em views.py, comente: db.delete()
        → O GET será processado, mas o aluno NÃO será removido.
        → assertEqual(count, 0) vai FALHAR: 1 != 0.
        → Descomente db.delete() → teste PASSA.
        =====================================================================
        """
        aluno = Alunos.objects.create(nome="Pedro", serie=7, nota_final=8)
        self.assertEqual(Alunos.objects.count(), 1)

        response = self.client.get(reverse('delete', args=[aluno.pk]))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Alunos.objects.count(), 0)

    # -----------------------------------------------------------------
    # TESTE 7 — FALHA ESPERADA: Visualizar aluno inexistente retorna 404
    # -----------------------------------------------------------------
    def test_falha_visualizar_aluno_inexistente(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que ao tentar visualizar um aluno com pk inexistente,
            a view retorna HTTP 404 (Not Found) em vez de um erro 500.

        PASSO A PASSO DO TESTE:
            1. Faz GET em /view/9999/ (pk que não existe no banco).
            2. Verifica que o status HTTP é 404.

        POR QUE ISSO É IMPORTANTE:
            A view view() usa get_object_or_404(), que automaticamente
            retorna 404 quando o objeto não é encontrado. Sem essa
            proteção, o sistema retornaria erro 500 (Internal Server Error),
            que é inaceitável em produção.

        RESULTADO ESPERADO:
            ✅ HTTP 404 (aluno não encontrado).

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view view() em views.py, troque get_object_or_404 por
           Alunos.objects.get(pk=pk).
        → O get() vai lançar DoesNotExist sem tratamento, resultando
           em HTTP 500 ao invés de 404.
        → O assertEqual(404) vai FALHAR: 500 != 404.
        → Reverta para get_object_or_404 → teste PASSA.
        =====================================================================
        """
        response = self.client.get(reverse('view', args=[9999]))
        self.assertEqual(response.status_code, 404)

    # -----------------------------------------------------------------
    # TESTE 8 — SUCESSO: Busca vazia retorna todos os alunos
    # -----------------------------------------------------------------
    def test_busca_vazia_retorna_todos(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que quando nenhum termo de busca é informado,
            a home exibe TODOS os alunos cadastrados.

        PASSO A PASSO DO TESTE:
            1. Cria 3 alunos: "Alice", "Bruno" e "Carlos".
            2. Faz GET na home SEM parâmetro 'search'.
            3. Verifica que os 3 nomes aparecem no HTML da resposta.

        O QUE ESTÁ SENDO TESTADO NA PRÁTICA:
            - Quando search é None, a view usa Alunos.objects.all().
            - O template renderiza todos os registros na tabela.
            - A paginação (Paginator com limite 5) exibe até 5 na 1ª página.

        RESULTADO ESPERADO:
            ✅ HTTP 200.
            ✅ "Alice", "Bruno" e "Carlos" aparecem na resposta.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view home(), troque:
              alunos = Alunos.objects.all().order_by('id')
           por:
              alunos = Alunos.objects.none()
        → A home vai retornar uma lista vazia.
        → O assertContains("Alice") vai FALHAR.
        → Reverta para .all() → teste PASSA.
        =====================================================================
        """
        Alunos.objects.create(nome="Alice", serie=2, nota_final=8)
        Alunos.objects.create(nome="Bruno", serie=3, nota_final=7)
        Alunos.objects.create(nome="Carlos", serie=4, nota_final=9)

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alice")
        self.assertContains(response, "Bruno")
        self.assertContains(response, "Carlos")