//+------------------------------------------------------------------+
//| Cardume - StrategyNone.mqh                                        |
//| Estrategia "Nenhuma": nunca opera. E o padrao do EA.              |
//| Serve para ligar o robo em modo observador (painel, risco, log)   |
//| sem risco nenhum de mandar ordem.                                 |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_STRATEGIES_STRATEGYNONE_MQH
#define CARDUME_STRATEGIES_STRATEGYNONE_MQH

#include "StrategyBase.mqh"

class CEstrategiaNenhuma : public CEstrategia
  {
public:
   virtual string    Nome(void) { return "Nenhuma"; }
   virtual ENUM_CARD_SINAL Sinal(const datetime agora, const int direcaoAtual) { return CARD_SINAL_NENHUM; }
  };

#endif
