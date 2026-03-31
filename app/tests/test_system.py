"""
=============================================================================
TESTES DE SISTEMA - Fluxos Completos (End-to-End)
=============================================================================
Tipo de Teste: SISTEMA
Objetivo: Simular fluxos COMPLETOS que um usuário real faria no sistema,
          testando múltiplas operações em sequência.

Diferença dos outros tipos:
  - Unitário: testa UM componente isolado (ex: modelo).
  - Integração: testa UMA operação completa (ex: uma view).
  - Sistema: testa um FLUXO de várias operações encadeadas.

Quantidade de testes: 5
  1. Ciclo CRUD completo: Create → Read → Update → Delete (SUCESSO)
  2. Cadastro com falha e recuperação (FALHA + SUCESSO)
  3. Cadastro em massa e verificação de listagem (SUCESSO)
  4. Edição com dados inválidos não altera registro original (FALHA esperada)
  5. Exclusão de um aluno não afeta os demais (SUCESSO)
=============================================================================
"""
from django.test import TestCase, Client
from django.urls import reverse
from app.models import Alunos


class TestFluxosSistema(TestCase):

    def setUp(self):
        self.client = Client()

    # -----------------------------------------------------------------
    # TESTE 1 — SUCESSO: Ciclo CRUD completo
    # -----------------------------------------------------------------
    def test_ciclo_crud_completo(self):
        """
        =====================================================================
        OBJETIVO:
            Este é o teste mais importante do sistema. Ele simula o fluxo
            completo que um usuário faria: cadastrar um aluno, visualizar
            seus dados, editar as informações e por fim deletar o registro.

        PASSO A PASSO DO TESTE:

        === PASSO 1: CREATE (Cadastrar) ===
            - Envia POST para /create/ com nome='Teste CRUD', serie=5, nota=7.
            - Busca o aluno no banco para confirmar que foi criado.
            - Verifica que o pk (ID) foi gerado automaticamente.

        === PASSO 2: READ (Visualizar) ===
            - Faz GET em /view/<pk>/ para abrir a página de detalhes.
            - Verifica que a página retorna status 200 (OK).
            - Verifica que o nome 'Teste CRUD' aparece no HTML.

        === PASSO 3: UPDATE (Editar) ===
            - Envia POST para /update/<pk>/ com novos dados.
            - Recarrega o aluno do banco (refresh_from_db).
            - Verifica que o nome mudou para 'CRUD Atualizado'.

        === PASSO 4: DELETE (Excluir) ===
            - Faz GET em /delete/<pk>/ para deletar o aluno.
            - Verifica que o aluno não existe mais no banco (count == 0).

        RESULTADO ESPERADO:
            ✅ Todas as 4 operações CRUD funcionam corretamente em sequência.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → OPÇÃO A (quebrar o DELETE):
           No arquivo views.py, na view delete(), COMENTE a linha:
               db.delete()
           Execute o teste → FALHA no Passo 4:
               AssertionError: 1 != 0
           (O aluno não foi deletado porque o delete() está comentado)
           DESCOMENTE a linha → teste PASSA.

        → OPÇÃO B (quebrar o UPDATE):
           No arquivo views.py, na view update(), COMENTE a linha:
               form.save()
           Execute o teste → FALHA no Passo 3:
               AssertionError: 'Teste CRUD' != 'CRUD Atualizado'
           (O aluno não foi atualizado porque o save() está comentado)
           DESCOMENTE → teste PASSA.
        =====================================================================
        """
        # === PASSO 1: CREATE ===
        self.client.post(reverse('create'), {
            'nome': 'Teste CRUD',
            'serie': 5,
            'nota_final': 7
        })
        aluno = Alunos.objects.get(nome='Teste CRUD')
        self.assertIsNotNone(aluno.pk)

        # === PASSO 2: READ ===
        resp = self.client.get(reverse('view', args=[aluno.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Teste CRUD')

        # === PASSO 3: UPDATE ===
        self.client.post(reverse('update', args=[aluno.pk]), {
            'nome': 'CRUD Atualizado',
            'serie': 6,
            'nota_final': 10
        })
        aluno.refresh_from_db()
        self.assertEqual(aluno.nome, 'CRUD Atualizado')

        # === PASSO 4: DELETE ===
        self.client.get(reverse('delete', args=[aluno.pk]))
        self.assertEqual(Alunos.objects.filter(pk=aluno.pk).count(), 0)

    # -----------------------------------------------------------------
    # TESTE 2 — FALHA + RECUPERAÇÃO: Cadastro incompleto seguido de
    #           cadastro correto
    # -----------------------------------------------------------------
    def test_falha_cadastro_e_recuperacao(self):
        """
        =====================================================================
        OBJETIVO:
            Demonstrar que o sistema protege contra dados incompletos
            e permite ao usuário tentar novamente com dados corretos.
            Este teste simula dois cenários em sequência:
            primeiro uma tentativa que falha, depois uma que funciona.

        PASSO A PASSO DO TESTE:

        === PASSO 1: TENTATIVA COM FALHA ===
            - Envia POST para /create/ com nome="" (vazio).
            - O ModelForm rejeita os dados (is_valid() retorna False).
            - Verifica que NENHUM aluno foi salvo no banco (count == 0).

        === PASSO 2: TENTATIVA COM SUCESSO ===
            - Envia POST para /create/ com nome="Recuperado" (válido).
            - O ModelForm aceita os dados e salva no banco.
            - Verifica que agora existe EXATAMENTE 1 aluno no banco.
            - Faz GET na home e verifica que "Recuperado" aparece na tela.

        RESULTADO ESPERADO:
            ✅ Passo 1: Banco permanece vazio (dados inválidos rejeitados).
            ✅ Passo 2: Aluno é criado e aparece na listagem.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → No Passo 2, altere 'nome': 'Recuperado' para 'nome': ''
        → Ambos os cadastros vão falhar (nenhum aluno será criado).
        → O assertEqual(count, 1) vai FALHAR com: 0 != 1
        → Isso demonstra que o sistema consistentemente rejeita dados
           inválidos.
        → Reverta para 'Recuperado' → teste PASSA.
        =====================================================================
        """
        # === PASSO 1: TENTATIVA COM FALHA ===
        self.client.post(reverse('create'), {
            'nome': '',
            'serie': 5,
            'nota_final': 7
        })
        self.assertEqual(Alunos.objects.count(), 0)

        # === PASSO 2: TENTATIVA COM SUCESSO ===
        self.client.post(reverse('create'), {
            'nome': 'Recuperado',
            'serie': 5,
            'nota_final': 7
        })
        self.assertEqual(Alunos.objects.count(), 1)

        # Verifica que o aluno aparece na listagem
        resp = self.client.get(reverse('home'))
        self.assertContains(resp, 'Recuperado')

    # -----------------------------------------------------------------
    # TESTE 3 — SUCESSO: Cadastro em massa e verificação de listagem
    # -----------------------------------------------------------------
    def test_cadastro_em_massa_e_listagem(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que o sistema consegue lidar com múltiplos cadastros
            consecutivos e que todos os alunos aparecem na listagem,
            respeitando a paginação configurada (5 itens por página).

        PASSO A PASSO DO TESTE:
            1. Cadastra 5 alunos via POST (lote completo de uma página).
            2. Verifica que existem exatamente 5 alunos no banco.
            3. Acessa a home (página 1) e verifica que todos aparecem
               (pois o Paginator aceita até 5 por página).

        POR QUE ISSO É IMPORTANTE:
            Testa a capacidade do sistema de lidar com volume de dados.
            A paginação com limite de 5 itens deve exibir todos os 5
            na primeira página, sem quebrar o layout.

        RESULTADO ESPERADO:
            ✅ 5 alunos criados no banco.
            ✅ Todos os 5 nomes aparecem na página 1.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view home(), altere Paginator(alunos, 5) para
           Paginator(alunos, 3).
        → Apenas 3 alunos aparecerão na página 1.
        → Os assertContains dos alunos 4 e 5 vão FALHAR.
        → Reverta para Paginator(alunos, 5) → teste PASSA.
        =====================================================================
        """
        nomes = ["Aluno A", "Aluno B", "Aluno C", "Aluno D", "Aluno E"]

        for i, nome in enumerate(nomes):
            self.client.post(reverse('create'), {
                'nome': nome,
                'serie': i + 1,
                'nota_final': 5 + i
            })

        # Verifica a quantidade no banco
        self.assertEqual(Alunos.objects.count(), 5)

        # Verifica que todos aparecem na home (página 1 com limite de 5)
        response = self.client.get(reverse('home'))
        for nome in nomes:
            self.assertContains(response, nome)

    # -----------------------------------------------------------------
    # TESTE 4 — FALHA ESPERADA: Edição com dados inválidos NÃO altera
    #           o registro original
    # -----------------------------------------------------------------
    def test_edicao_com_dados_invalidos_nao_altera(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que ao tentar editar um aluno com dados inválidos
            (nome vazio), o registro original no banco NÃO é alterado.
            O formulário deve rejeitar a edição e manter o dado anterior.

        PASSO A PASSO DO TESTE:
            1. Cria um aluno "Marcos" com serie=6 e nota_final=8.
            2. Envia POST para update com nome="" (vazio — inválido).
            3. Recarrega o aluno do banco (refresh_from_db).
            4. Verifica que o nome original "Marcos" permanece inalterado.

        POR QUE ISSO É IMPORTANTE:
            Se a view não validar os dados antes de salvar, uma edição
            com dados inválidos poderia corromper o registro existente.
            O ModelForm protege contra isso: is_valid() retorna False
            e o save() NÃO é executado.

        RESULTADO ESPERADO:
            ✅ O nome permanece "Marcos" (edição com dado inválido rejeitada).
            ✅ A serie permanece 6 e nota_final permanece 8.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view update(), remova o 'if form.is_valid():' e deixe
           apenas 'form.save()'.
        → O formulário será salvo MESMO com dados inválidos.
        → O nome será alterado para "" (vazio).
        → assertEqual("Marcos") vai FALHAR: '' != 'Marcos'.
        → Reverta o if → teste PASSA.
        =====================================================================
        """
        aluno = Alunos.objects.create(nome="Marcos", serie=6, nota_final=8)

        # Tenta editar com nome vazio (inválido)
        self.client.post(reverse('update', args=[aluno.pk]), {
            'nome': '',
            'serie': 9,
            'nota_final': 10
        })

        # O registro original NÃO deve ter sido alterado
        aluno.refresh_from_db()
        self.assertEqual(aluno.nome, "Marcos")
        self.assertEqual(aluno.serie, 6)
        self.assertEqual(aluno.nota_final, 8)

    # -----------------------------------------------------------------
    # TESTE 5 — SUCESSO: Exclusão de um aluno NÃO afeta os demais
    # -----------------------------------------------------------------
    def test_exclusao_nao_afeta_demais_alunos(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que ao deletar UM aluno específico, os demais
            alunos permanecem intactos no banco de dados.

        PASSO A PASSO DO TESTE:
            1. Cria 3 alunos: "Rosa", "Julio" e "Sandra".
            2. Deleta apenas "Julio" via GET em /delete/<pk>/.
            3. Verifica que restam exatamente 2 alunos no banco.
            4. Verifica que "Rosa" e "Sandra" ainda existem.
            5. Verifica que "Julio" NÃO existe mais.

        POR QUE ISSO É IMPORTANTE:
            A exclusão deve ser cirúrgica — apenas o registro selecionado
            deve ser removido. Se houvesse um bug que deletasse todos
            os registros (como Alunos.objects.all().delete()), este
            teste detectaria imediatamente.

        RESULTADO ESPERADO:
            ✅ count == 2 (apenas Julio foi removido).
            ✅ "Rosa" e "Sandra" existem no banco.
            ✅ "Julio" não existe mais.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Na view delete(), troque:
              db = get_object_or_404(Alunos, pk=pk)
              db.delete()
           por:
              Alunos.objects.all().delete()
        → TODOS os alunos serão deletados.
        → assertEqual(count, 2) vai FALHAR: 0 != 2.
        → Reverta → teste PASSA.
        =====================================================================
        """
        rosa = Alunos.objects.create(nome="Rosa", serie=3, nota_final=8)
        julio = Alunos.objects.create(nome="Julio", serie=5, nota_final=6)
        sandra = Alunos.objects.create(nome="Sandra", serie=7, nota_final=9)

        # Deleta apenas Julio
        self.client.get(reverse('delete', args=[julio.pk]))

        # Verifica que restam 2 alunos
        self.assertEqual(Alunos.objects.count(), 2)

        # Verifica que os alunos corretos permanecem
        self.assertTrue(Alunos.objects.filter(nome="Rosa").exists())
        self.assertTrue(Alunos.objects.filter(nome="Sandra").exists())
        self.assertFalse(Alunos.objects.filter(nome="Julio").exists())