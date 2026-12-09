//+------------------------------------------------------------------+
//| Cardume - StrategyBase.mqh                                        |
//| Interface de plugin de estrategia.                                |
//|                                                                  |
//| Uma estrategia SO decide a direcao desejada. Ela nao envia ordem, |
//| nao mexe em stop e nao conhece risco: isso e trabalho do nucleo.  |
//| Assim qualquer estrategia herda de graca horario, kill switch,    |
//| stop obrigatorio, zeragem e diario de negocios.                   |
//|                                                                  |
//| Para criar uma estrategia nova veja docs/ESTRATEGIAS.md.          |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_STRATEGIES_STRATEGYBASE_MQH
#define CARDUME_STRATEGIES_STRATEGYBASE_MQH

#include "../Core/Defs.mqh"
#include "../Core/Logger.mqh"

class CEstrategia
  {
protected:
   string            m_simbolo;
   ENUM_TIMEFRAMES   m_tf;

public:
                     CEstrategia(void) : m_simbolo(""), m_tf(PERIOD_CURRENT) {}
   virtual          ~CEstrategia(void) {}

   // Nome curto, usado no comentario das ordens e nos logs.
   virtual string    Nome(void) { return "base"; }

   // Prepara indicadores/estado. Retorne false para impedir o EA de iniciar.
   virtual bool      Init(const string simbolo, const ENUM_TIMEFRAMES tf)
     {
      m_simbolo = simbolo;
      m_tf = tf;
      return true;
     }

   // Libera indicadores.
   virtual void      Deinit(void) {}

   // Chamado a cada tick (para estrategias de fluxo). Opcional.
   virtual void      AoTick(const MqlTick &tick) {}

   // Chamado na abertura de cada barra nova do timeframe da estrategia.
   // Use somente barras FECHADAS (indice >= 1) para evitar olhar o futuro.
   // direcaoAtual: +1 comprado, -1 vendido, 0 zerado.
   virtual ENUM_CARD_SINAL Sinal(const datetime agora, const int direcaoAtual) = 0;
  };

#endif
