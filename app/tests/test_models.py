"""
=============================================================================
TESTES UNITÁRIOS - Model Alunos
=============================================================================
Tipo de Teste: UNITÁRIO
Objetivo: Testar o modelo Alunos de forma ISOLADA, apenas verificando
          se os dados são criados, salvos e validados corretamente,
          sem envolver views, URLs ou templates.

Quantidade de testes: 5
  1. Criação com dados válidos (SUCESSO)
  2. Validação de nome vazio (FALHA esperada)
  3. Busca por aluno inexistente (FALHA esperada)
  4. Atualização parcial de um campo (SUCESSO)
  5. Criação de alunos com mesmo nome (SUCESSO — sem unicidade)
=============================================================================
"""
from django.test import TestCase
from django.core.exceptions import ValidationError
from app.models import Alunos


class TestModelAlunos(TestCase):

    # -----------------------------------------------------------------
    # TESTE 1 — SUCESSO: Criar aluno com dados válidos
    # -----------------------------------------------------------------
    def test_criar_aluno_com_dados_validos(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar se o modelo Alunos consegue criar e salvar um registro
            com todos os campos preenchidos corretamente.

        PASSO A PASSO DO TESTE:
            1. Cria um objeto Alunos com nome="Leonardo", serie=6, nota_final=8
            2. Usa assertEqual para comparar cada campo com o valor esperado.
            3. Verifica que o Django atribuiu um ID automático (pk não é None).

        RESULTADO ESPERADO:
            ✅ Todos os campos devem corresponder aos valores informados.
            ✅ O campo pk (chave primária) deve ter sido gerado automaticamente.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Linha: self.assertEqual(aluno.nome, "Leonardo")
        → Altere "Leonardo" para outro nome, ex: "João"
        → Execute o teste e ele vai FALHAR com a mensagem:
           AssertionError: 'Leonardo' != 'João'
        → Isso demonstra que o teste detecta quando o dado esperado
           não corresponde ao dado real.
        → Reverta para "Leonardo" e o teste volta a PASSAR.
        =====================================================================
        """
        aluno = Alunos.objects.create(
            nome="Leonardo",
            serie=6,
            nota_final=8
        )

        # Verifica que cada campo foi salvo corretamente
        self.assertEqual(aluno.nome, "Leonardo")
        self.assertEqual(aluno.serie, 6)
        self.assertEqual(aluno.nota_final, 8)

        # Verifica que o banco gerou um ID automático
        self.assertIsNotNone(aluno.pk)

    # -----------------------------------------------------------------
    # TESTE 2 — FALHA ESPERADA: Nome vazio deve ser rejeitado
    # -----------------------------------------------------------------
    def test_falha_campo_nome_vazio(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que o modelo NÃO permite criar um aluno com nome vazio.
            O Django deve lançar um ValidationError ao validar o objeto.

        PASSO A PASSO DO TESTE:
            1. Cria um objeto Alunos com nome="" (vazio).
            2. Chama full_clean() para forçar a validação do Django.
            3. Usa assertRaises para verificar que um ValidationError
               é lançado.

        POR QUE full_clean()?
            O Django NÃO valida automaticamente ao chamar save().
            A validação só ocorre via full_clean() ou pelo ModelForm.
            Quando usamos o formulário na tela, o ModelForm chama
            full_clean() internamente, protegendo contra dados vazios.

        RESULTADO ESPERADO:
            ✅ O ValidationError deve ser lançado.
            ✅ Nenhum aluno com nome vazio deve existir no banco.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Linha: aluno = Alunos(nome="", serie=5, nota_final=8)
        → Altere nome="" para nome="João" (um nome válido)
        → O full_clean() NÃO vai lançar exceção, então o assertRaises
           vai FALHAR com: ValidationError not raised
        → Isso demonstra que o teste só passa quando o nome está vazio.
        → Reverta para nome="" e o teste volta a PASSAR.
        =====================================================================
        """
        aluno = Alunos(nome="", serie=5, nota_final=8)

        with self.assertRaises(ValidationError):
            aluno.full_clean()

    # -----------------------------------------------------------------
    # TESTE 3 — FALHA ESPERADA: Buscar aluno que não existe
    # -----------------------------------------------------------------
    def test_falha_buscar_aluno_inexistente(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que ao buscar um aluno com ID inexistente, o Django
            lança a exceção DoesNotExist corretamente.

        PASSO A PASSO DO TESTE:
            1. Tenta buscar um aluno com pk=9999 (que não existe no banco).
            2. Usa assertRaises para verificar que DoesNotExist é lançado.

        POR QUE ISSO É IMPORTANTE:
            Na view view(), edit() e delete(), o código usa:
                Alunos.objects.get(pk=pk)
            Se o pk for inválido e NÃO houver tratamento, o sistema quebra
            com erro 500. Este teste comprova que a exceção é lançada,
            evidenciando que as views deveriam tratá-la.

        RESULTADO ESPERADO:
            ✅ DoesNotExist deve ser lançado ao buscar pk=9999.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Antes do assertRaises, adicione a linha:
              Alunos.objects.create(nome="Teste", serie=5, nota_final=7)
        → E troque pk=9999 pelo pk do aluno criado (ex: pk=1)
        → O get() vai ENCONTRAR o aluno, NÃO lançará exceção,
           e o assertRaises vai FALHAR com: DoesNotExist not raised
        → Remova a linha adicionada e volte pk=9999 → teste PASSA.
        =====================================================================
        """
        with self.assertRaises(Alunos.DoesNotExist):
            Alunos.objects.get(pk=9999)

    # -----------------------------------------------------------------
    # TESTE 4 — SUCESSO: Atualizar apenas um campo do aluno
    # -----------------------------------------------------------------
    def test_atualizar_campo_parcial(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que é possível alterar APENAS UM campo do aluno
            sem afetar os demais campos. Isso simula uma edição parcial.

        PASSO A PASSO DO TESTE:
            1. Cria um aluno com nome="Original", serie=3, nota_final=6.
            2. Altera SOMENTE o campo nome para "Editado".
            3. Salva o objeto no banco.
            4. Recarrega do banco (refresh_from_db) para confirmar.
            5. Verifica que o nome mudou, mas serie e nota_final
               permanecem inalterados.

        POR QUE ISSO É IMPORTANTE:
            Na view de edição (update), o formulário pode ser preenchido
            parcialmente. Precisamos garantir que os campos não editados
            mantêm seus valores originais.

        RESULTADO ESPERADO:
            ✅ nome == "Editado"
            ✅ serie == 3 (inalterado)
            ✅ nota_final == 6 (inalterado)

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Após aluno.save(), adicione: aluno.serie = 99
        → Antes do refresh_from_db → serie seria 99.
        → Mas o refresh_from_db recarrega do banco, voltando a 3.
        → Mude o assertEqual de 3 para 99 → FALHA: 3 != 99.
        → Reverta para 3 → teste PASSA.
        =====================================================================
        """
        aluno = Alunos.objects.create(nome="Original", serie=3, nota_final=6)

        # Altera apenas o nome
        aluno.nome = "Editado"
        aluno.save()

        # Recarrega do banco para confirmar persistência
        aluno.refresh_from_db()
        self.assertEqual(aluno.nome, "Editado")
        self.assertEqual(aluno.serie, 3)       # Não deve ter mudado
        self.assertEqual(aluno.nota_final, 6)  # Não deve ter mudado

    # -----------------------------------------------------------------
    # TESTE 5 — SUCESSO: Criar dois alunos com o mesmo nome
    # -----------------------------------------------------------------
    def test_criar_alunos_com_mesmo_nome(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que o modelo PERMITE criar dois alunos com o mesmo
            nome, pois o campo 'nome' não tem restrição de unicidade
            (unique=True não foi definido).

        PASSO A PASSO DO TESTE:
            1. Cria dois alunos com nome="João Silva".
            2. Verifica que existem exatamente 2 registros no banco.
            3. Filtra por nome="João Silva" e confirma que retorna 2.

        POR QUE ISSO É IMPORTANTE:
            Em muitos sistemas, nomes duplicados são aceitáveis
            (homônimos existem). Porém, em outros contextos, isso
            pode causar problemas na busca. Este teste documenta
            que o sistema ACEITA duplicatas por design.

        RESULTADO ESPERADO:
            ✅ Dois registros com o mesmo nome existem no banco.
            ✅ Filtro por nome retorna exatamente 2 resultados.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → No models.py, troque:
              nome = models.CharField(max_length=100)
           por:
              nome = models.CharField(max_length=100, unique=True)
        → Rode as migrações. O segundo create() vai lançar IntegrityError.
        → O teste vai FALHAR porque o banco rejeita duplicatas.
        → Reverta o unique=True → teste PASSA.
        =====================================================================
        """
        Alunos.objects.create(nome="João Silva", serie=5, nota_final=7)
        Alunos.objects.create(nome="João Silva", serie=8, nota_final=9)

        self.assertEqual(Alunos.objects.count(), 2)
        self.assertEqual(Alunos.objects.filter(nome="João Silva").count(), 2)