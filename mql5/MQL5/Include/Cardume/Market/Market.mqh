//+------------------------------------------------------------------+
//| Cardume - Market.mqh                                              |
//| Informacoes do contrato (tick, valor do ponto, volume, vencimento)|
//| e normalizacao de precos/volumes.                                 |
//|                                                                  |
//| No WIN: preco em pontos do indice, SYMBOL_POINT = 1,              |
//| tick minimo = 5 pontos, 1 ponto = R$ 0,20 por contrato.           |
//| Todas as distancias do Cardume ("Pts") sao em multiplos de        |
//| SYMBOL_POINT, ou seja, pontos do indice no WIN.                   |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_MARKET_MARKET_MQH
#define CARDUME_MARKET_MARKET_MQH

#include "../Core/Defs.mqh"
#include "../Core/Logger.mqh"
#include "../Core/TimeUtils.mqh"

class CMercado
  {
private:
   string            m_simbolo;
   int               m_digitos;
   double            m_ponto;
   double            m_tick;
   double            m_valorTick;
   double            m_volMin;
   double            m_volMax;
   double            m_volPasso;

public:
                     CMercado(void) : m_simbolo(""), m_digitos(0), m_ponto(0), m_tick(0),
                     m_valorTick(0), m_volMin(0), m_volMax(0), m_volPasso(0) {}

   bool              Init(const string simbolo)
     {
      m_simbolo = simbolo;
      if(!SymbolSelect(simbolo, true))
        {
         CLog::Erro("Simbolo nao encontrado: " + simbolo);
         return false;
        }
      m_digitos   = (int)SymbolInfoInteger(simbolo, SYMBOL_DIGITS);
      m_ponto     = SymbolInfoDouble(simbolo, SYMBOL_POINT);
      m_tick      = SymbolInfoDouble(simbolo, SYMBOL_TRADE_TICK_SIZE);
      m_valorTick = SymbolInfoDouble(simbolo, SYMBOL_TRADE_TICK_VALUE);
      m_volMin    = SymbolInfoDouble(simbolo, SYMBOL_VOLUME_MIN);
      m_volMax    = SymbolInfoDouble(simbolo, SYMBOL_VOLUME_MAX);
      m_volPasso  = SymbolInfoDouble(simbolo, SYMBOL_VOLUME_STEP);
      if(m_ponto <= 0 || m_tick <= 0 || m_volPasso <= 0)
        {
         CLog::Erro(StringFormat("Propriedades invalidas em %s (ponto=%.5f tick=%.5f passo=%.2f)",
                                 simbolo, m_ponto, m_tick, m_volPasso));
         return false;
        }
      CLog::Info(StringFormat("Simbolo %s | ponto=%g | tick=%g | valor do tick=%.2f | volume min=%g max=%g passo=%g",
                              simbolo, m_ponto, m_tick, m_valorTick, m_volMin, m_volMax, m_volPasso));
      return true;
     }

   string            Nome(void)      const { return m_simbolo; }
   double            Ponto(void)     const { return m_ponto; }
   double            Tick(void)      const { return m_tick; }
   double            Bid(void)       const { return SymbolInfoDouble(m_simbolo, SYMBOL_BID); }
   double            Ask(void)       const { return SymbolInfoDouble(m_simbolo, SYMBOL_ASK); }

   // Cotacao utilizavel? Descarta bid/ask zerados, book cruzado (leilao) e
   // spread absurdo. O feed da B3 traz cotacoes assim de vez em quando
   // (medido: bid=0 e ask=0 em ticks de 12/2026). Usar uma delas no P/L
   // aberto dispararia a perda maxima do dia sem perda de verdade.
   bool              CotacaoValida(const int spreadMaxTicks = CARDUME_SPREAD_MAX_TICKS) const
     {
      double b = Bid(), a = Ask();
      if(b <= 0 || a <= 0 || a < b)
         return false;
      return (a - b) <= spreadMaxTicks * m_tick + m_tick / 2.0;
     }

   // R$ por ponto por contrato (WIN: valor do tick 1,00 / tick 5 = 0,20).
   double            ValorPorPonto(void) const { return m_tick > 0 ? m_valorTick / m_tick * m_ponto : 0.0; }

   // Arredonda o preco para o tick valido mais proximo (5 pontos no WIN).
   double            NormalizarPreco(const double preco) const
     {
      return NormalizeDouble(MathRound(preco / m_tick) * m_tick, m_digitos);
     }

   // Distancia em pontos -> distancia em preco.
   double            Distancia(const int pontos) const { return pontos * m_ponto; }

   // Arredonda o volume para baixo no passo do contrato. 0 = invalido.
   double            NormalizarVolume(const double volume) const
     {
      double v = MathFloor(volume / m_volPasso + 1e-9) * m_volPasso;
      if(v < m_volMin)
         return 0.0;
      if(v > m_volMax)
         v = m_volMax;
      return NormalizeDouble(v, 2);
     }

   // Vencimento do contrato (0 se o simbolo nao informa).
   datetime          Vencimento(void) const
     {
      return (datetime)SymbolInfoInteger(m_simbolo, SYMBOL_EXPIRATION_TIME);
     }

   // Hoje e o dia do vencimento? (no vencimento o WIN para mais cedo)
   bool              VenceHoje(const datetime agora) const
     {
      datetime v = Vencimento();
      return v > 0 && CardInicioDoDia(v) == CardInicioDoDia(agora);
     }

   // Dias corridos ate o vencimento (-1 se desconhecido).
   int               DiasParaVencer(const datetime agora) const
     {
      datetime v = Vencimento();
      if(v <= 0)
         return -1;
      return (int)((CardInicioDoDia(v) - CardInicioDoDia(agora)) / 86400);
     }

   // Conta netting (padrao da B3)?
   static bool       ContaNetting(void)
     {
      ENUM_ACCOUNT_MARGIN_MODE modo = (ENUM_ACCOUNT_MARGIN_MODE)AccountInfoInteger(ACCOUNT_MARGIN_MODE);
      return modo != ACCOUNT_MARGIN_MODE_RETAIL_HEDGING;
     }
  };

#endif
