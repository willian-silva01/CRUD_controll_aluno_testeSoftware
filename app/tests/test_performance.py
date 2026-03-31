"""
=============================================================================
TESTES DE PERFORMANCE - Tempo de Resposta
=============================================================================
Tipo de Teste: PERFORMANCE
Objetivo: Verificar se o sistema responde dentro de limites aceitáveis
          de tempo. Enquanto os outros testes verificam SE funciona,
          estes verificam se funciona RÁPIDO o suficiente.

Quantidade de testes: 2
  1. Velocidade de resposta da home (SUCESSO)
  2. Performance com 50 alunos no banco (SUCESSO - teste de carga)
=============================================================================
"""
from django.test import TestCase, Client
from django.urls import reverse
from app.models import Alunos
import time


class TestPerformance(TestCase):

    # -----------------------------------------------------------------
    # TESTE 1 — SUCESSO: A home deve responder em menos de 2 segundos
    # -----------------------------------------------------------------
    def test_velocidade_resposta_home(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que a página home (listagem de alunos) carrega
            em menos de 2 segundos.

        PASSO A PASSO DO TESTE:
            1. Captura o tempo ANTES da requisição (time.time()).
            2. Faz uma requisição GET para a home.
            3. Captura o tempo DEPOIS da requisição.
            4. Calcula a diferença (tempo total de resposta).
            5. Usa assertLess para verificar que o tempo < 2.0 segundos.

        POR QUE 2 SEGUNDOS?
            É um padrão razoável para aplicações web internas/acadêmicas.
            Páginas que demoram mais de 2s causam má experiência ao usuário.

        RESULTADO ESPERADO:
            ✅ A home carrega em menos de 2.0 segundos.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Linha: self.assertLess(tempo, 2.0)
        → Altere 2.0 para 0.0001 (um décimo de milissegundo)
        → O teste vai FALHAR pois nenhuma página carrega nesse tempo:
           AssertionError: 0.015 is not less than 0.0001
        → Isso demonstra como testes de performance detectam
           degradação de tempo.
        → Reverta para 2.0 → teste PASSA.
        =====================================================================
        """
        inicio = time.time()
        response = self.client.get(reverse('home'))
        fim = time.time()

        tempo = fim - inicio

        self.assertEqual(response.status_code, 200)
        self.assertLess(tempo, 2.0,
            f"A home demorou {tempo:.4f}s para carregar (limite: 2.0s)")

    # -----------------------------------------------------------------
    # TESTE 2 — SUCESSO: Home com 50 alunos deve continuar rápida
    # -----------------------------------------------------------------
    def test_performance_com_50_alunos(self):
        """
        =====================================================================
        OBJETIVO:
            Verificar que a home continua respondendo rápido mesmo com
            50 alunos cadastrados no banco. Este é um teste de CARGA.

        PASSO A PASSO DO TESTE:
            1. Cria 50 alunos no banco de dados em um loop.
            2. Captura o tempo ANTES da requisição.
            3. Faz GET na home.
            4. Captura o tempo DEPOIS.
            5. Verifica que o tempo < 2.0 segundos.
            6. Verifica que a página retornou status 200.

        POR QUE ESTE TESTE É IMPORTANTE:
            Consultas ao banco podem ficar lentas com muitos registros.
            A paginação (5 por página) deveria manter a performance
            estável independente do total de dados no banco.
            Se este teste falhar, indica necessidade de otimização
            (ex: adicionar índices no banco de dados).

        RESULTADO ESPERADO:
            ✅ A home carrega em menos de 2.0s com 50 alunos no banco.

        TARGET PARA DEMONSTRAR FALHA NA APRESENTAÇÃO:
        -----------------------------------------------
        → Linha: self.assertLess(tempo, 2.0)
        → Altere 2.0 para 0.0001 (praticamente impossível)
        → O teste FALHA, mostrando que com muitos dados o sistema
           precisa de mais tempo.
        → Reverta para 2.0 → teste PASSA.

        → OPÇÃO B (demonstrar impacto de carga):
           Altere range(50) para range(5000) (5 mil alunos)
           e mantenha o limite em 2.0s.
           Se o teste falhar, demonstra o limite de carga do sistema.
        =====================================================================
        """
        # Cria 50 alunos no banco
        for i in range(50):
            Alunos.objects.create(
                nome=f"Aluno {i}",
                serie=(i % 9) + 1,
                nota_final=i % 11
            )

        # Mede o tempo de resposta
        inicio = time.time()
        response = self.client.get(reverse('home'))
        fim = time.time()

        tempo = fim - inicio

        self.assertEqual(response.status_code, 200)
        self.assertLess(tempo, 2.0,
            f"Home com 50 alunos demorou {tempo:.4f}s (limite: 2.0s)")