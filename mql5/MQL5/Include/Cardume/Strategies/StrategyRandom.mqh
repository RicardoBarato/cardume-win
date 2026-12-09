//+------------------------------------------------------------------+
//| Cardume - StrategyRandom.mqh                                      |
//| Estrategia "Aleatoria": entra em direcao sorteada.                |
//|                                                                  |
//| NAO e para ganhar dinheiro. Tem dois usos:                        |
//|  1. Teste de infraestrutura: exercita ordens, stops, zeragem,     |
//|     kill switch e diario no Strategy Tester ou em conta demo.     |
//|  2. Benchmark: toda estrategia candidata precisa bater, com       |
//|     folga estatistica, o mesmo robo entrando em direcao aleatoria |
//|     com o mesmo stop/alvo/horario. Rode varias sementes.          |
//| Com a mesma semente o resultado e reprodutivel.                   |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_STRATEGIES_STRATEGYRANDOM_MQH
#define CARDUME_STRATEGIES_STRATEGYRANDOM_MQH

#include "StrategyBase.mqh"

class CEstrategiaAleatoria : public CEstrategia
  {
private:
   double            m_probEntrada;   // probabilidade de entrar a cada barra (0..1)
   int               m_semente;

public:
                     CEstrategiaAleatoria(const double probEntrada, const int semente)
      : m_probEntrada(probEntrada), m_semente(semente) {}

   virtual string    Nome(void) { return "Aleatoria"; }

   virtual bool      Init(const string simbolo, const ENUM_TIMEFRAMES tf)
     {
      CEstrategia::Init(simbolo, tf);
      if(m_probEntrada <= 0.0 || m_probEntrada > 1.0)
        {
         CLog::Erro("Aleatoria: probabilidade de entrada deve estar entre 0 e 1.");
         return false;
        }
      MathSrand(m_semente);
      CLog::Info(StringFormat("Aleatoria: prob=%.3f por barra, semente=%d", m_probEntrada, m_semente));
      return true;
     }

   virtual ENUM_CARD_SINAL Sinal(const datetime agora, const int direcaoAtual)
     {
      if(direcaoAtual != 0)
         return CARD_SINAL_NENHUM;           // deixa stop/alvo/zeragem trabalharem
      double sorteio = MathRand() / 32767.0;
      if(sorteio >= m_probEntrada)
         return CARD_SINAL_NENHUM;
      return (MathRand() % 2 == 0) ? CARD_SINAL_COMPRA : CARD_SINAL_VENDA;
     }
  };

#endif
