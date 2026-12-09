# Escrevendo uma estratégia

Uma estratégia no Cardume **só decide a direção**. Ordem, stop, horário, risco e
diário são do núcleo. Assim nenhuma estratégia consegue "esquecer" a segurança.

## 1. Crie o plugin

`mql5/MQL5/Include/Cardume/Strategies/StrategyMinhaIdeia.mqh`:

```cpp
#ifndef CARDUME_STRATEGIES_STRATEGYMINHAIDEIA_MQH
#define CARDUME_STRATEGIES_STRATEGYMINHAIDEIA_MQH

#include "StrategyBase.mqh"

class CEstrategiaMinhaIdeia : public CEstrategia
  {
private:
   int               m_periodo;
   int               m_hMedia;
public:
                     CEstrategiaMinhaIdeia(const int periodo) : m_periodo(periodo), m_hMedia(INVALID_HANDLE) {}

   virtual string    Nome(void) { return "MinhaIdeia"; }

   virtual bool      Init(const string simbolo, const ENUM_TIMEFRAMES tf)
     {
      CEstrategia::Init(simbolo, tf);
      m_hMedia = iMA(simbolo, tf, m_periodo, 0, MODE_EMA, PRICE_CLOSE);
      return m_hMedia != INVALID_HANDLE;
     }

   virtual void      Deinit(void) { if(m_hMedia != INVALID_HANDLE) IndicatorRelease(m_hMedia); }

   virtual ENUM_CARD_SINAL Sinal(const datetime agora, const int direcaoAtual)
     {
      double m[];
      if(CopyBuffer(m_hMedia, 0, 1, 1, m) != 1)       // barra 1 = ultima FECHADA
         return CARD_SINAL_NENHUM;
      double fech = iClose(m_simbolo, m_tf, 1);
      if(fech > m[0]) return CARD_SINAL_COMPRA;
      if(fech < m[0]) return CARD_SINAL_VENDA;
      return CARD_SINAL_NENHUM;
     }
  };

#endif
```

Regras:

- Use **somente barras fechadas** (índice ≥ 1). Barra 0 olha o futuro no backtest.
- `Sinal()` é chamado uma vez por barra nova do timeframe da estratégia.
- Para fluxo (ticks), sobrescreva `AoTick()` e acumule estado ali.
- Devolva `CARD_SINAL_ZERAR` para pedir saída; `CARD_SINAL_NENHUM` para manter.

## 2. Registre

Em `Core/Defs.mqh`, acrescente ao `ENUM_CARD_ESTRATEGIA`:

```cpp
CARD_EST_MINHA_IDEIA = 2   // Minha ideia (descricao curta)
```

Em `Experts/Cardume/Cardume.mq5`: inclua o arquivo, adicione os `input` da estratégia
num grupo próprio e um `case` em `CriarEstrategia()`.

## 3. Valide

Siga o [protocolo de validação](VALIDACAO.md) e anexe ao PR: pré-registro, DSR, PBO,
walk-forward, Monte Carlo e comparação com a `Aleatoria`.
