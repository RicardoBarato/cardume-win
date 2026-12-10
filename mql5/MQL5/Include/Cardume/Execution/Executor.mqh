//+------------------------------------------------------------------+
//| Cardume - Executor.mqh                                            |
//| Envio de ordens, posicao do robo e ajuste de stops.               |
//|                                                                  |
//| Regras:                                                           |
//|  - toda entrada sai com stop (o EA recusa iniciar sem stop)       |
//|  - a posicao do robo e identificada por simbolo + magic           |
//|  - B3 e netting: uma posicao por simbolo. NAO opere manualmente   |
//|    o mesmo simbolo na mesma conta com o robo ligado.              |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_EXECUTION_EXECUTOR_MQH
#define CARDUME_EXECUTION_EXECUTOR_MQH

#include <Trade\Trade.mqh>
#include "../Core/Logger.mqh"
#include "../Market/Market.mqh"

class CExecutor
  {
private:
   CTrade            m_trade;
   CMercado         *m_mercado;
   ulong             m_magic;
   datetime          m_ultimaFalhaZerar;

   bool              Resultado(const string acao)
     {
      uint rc = m_trade.ResultRetcode();
      if(rc == TRADE_RETCODE_DONE || rc == TRADE_RETCODE_DONE_PARTIAL || rc == TRADE_RETCODE_PLACED)
        {
         CLog::Info(StringFormat("%s: OK (ordem %I64u, negocio %I64u, preco %g, volume %g)", acao,
                                 m_trade.ResultOrder(), m_trade.ResultDeal(), m_trade.ResultPrice(),
                                 m_trade.ResultVolume()));
         return true;
        }
      CLog::Erro(StringFormat("%s: FALHOU retcode=%u (%s)", acao, rc, m_trade.ResultRetcodeDescription()));
      return false;
     }

   // Seleciona a posicao do robo (simbolo + magic). true se existe.
   bool              Selecionar(void) const
     {
      for(int i = PositionsTotal() - 1; i >= 0; i--)
        {
         ulong t = PositionGetTicket(i);
         if(t == 0)
            continue;
         if(PositionGetString(POSITION_SYMBOL) == m_mercado.Nome()
            && (ulong)PositionGetInteger(POSITION_MAGIC) == m_magic)
            return true;
        }
      return false;
     }

public:
                     CExecutor(void) : m_mercado(NULL), m_magic(0), m_ultimaFalhaZerar(0) {}

   bool              Init(CMercado *mercado, const ulong magic, const int desvioPts)
     {
      m_mercado = mercado;
      m_magic = magic;
      m_trade.SetExpertMagicNumber(magic);
      m_trade.SetDeviationInPoints(desvioPts);
      m_trade.SetMarginMode();
      m_trade.LogLevel(LOG_LEVEL_ERRORS);
      if(!m_trade.SetTypeFillingBySymbol(mercado.Nome()))
         CLog::Aviso("Nao foi possivel detectar o tipo de preenchimento; usando o padrao.");
      return true;
     }

   // +1 comprado, -1 vendido, 0 zerado.
   int               Direcao(void) const
     {
      if(!Selecionar())
         return 0;
      return PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
     }

   bool              TemPosicao(void) const { return Selecionar(); }

   double            Volume(void) const { return Selecionar() ? PositionGetDouble(POSITION_VOLUME) : 0.0; }

   // P/L flutuante da posicao do robo em R$, marcado no preco de SAIDA
   // (bid para comprado, ask para vendido). Calculado aqui, e nao com
   // POSITION_PROFIT: em contratos de bolsa o terminal usa o ultimo negocio,
   // e no testador com ticks gerados ele vem zerado (P/L de -R$ 34 mil numa
   // posicao 1 ponto contra). Quem chama deve checar CMercado::CotacaoValida().
   double            ResultadoAberto(void) const
     {
      if(!Selecionar())
         return 0.0;
      int dir = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      double saida = dir > 0 ? m_mercado.Bid() : m_mercado.Ask();
      if(saida <= 0)
         return 0.0;
      double pontos = (saida - PositionGetDouble(POSITION_PRICE_OPEN)) * dir / m_mercado.Ponto();
      return pontos * m_mercado.ValorPorPonto() * PositionGetDouble(POSITION_VOLUME)
             + PositionGetDouble(POSITION_SWAP);
     }

   // Abre a mercado com stop obrigatorio. direcao = +1 compra, -1 venda.
   bool              Abrir(const int direcao, const double volume, const int stopPts,
                           const int alvoPts, const string comentario)
     {
      if(stopPts <= 0)
        {
         CLog::Erro("Entrada recusada: stop obrigatorio.");
         return false;
        }
      double preco = direcao > 0 ? m_mercado.Ask() : m_mercado.Bid();
      if(preco <= 0)
        {
         CLog::Erro("Entrada recusada: sem cotacao.");
         return false;
        }
      double sl = m_mercado.NormalizarPreco(preco - direcao * m_mercado.Distancia(stopPts));
      double tp = alvoPts > 0 ? m_mercado.NormalizarPreco(preco + direcao * m_mercado.Distancia(alvoPts)) : 0.0;
      string acao = StringFormat("%s %g %s (stop %g, alvo %g)", direcao > 0 ? "COMPRA" : "VENDA",
                                 volume, m_mercado.Nome(), sl, tp);
      if(direcao > 0)
         m_trade.Buy(volume, m_mercado.Nome(), preco, sl, tp, comentario);
      else
         m_trade.Sell(volume, m_mercado.Nome(), preco, sl, tp, comentario);
      return Resultado(acao);
     }

   // Zera a posicao do robo. Evita reenviar em loop se a corretora rejeitar.
   bool              Zerar(const string motivo)
     {
      if(!Selecionar())
         return true;
      if(m_ultimaFalhaZerar > 0 && TimeCurrent() - m_ultimaFalhaZerar < 2)
         return false;
      ulong ticket = (ulong)PositionGetInteger(POSITION_TICKET);
      CLog::Info("Zerando posicao: " + motivo);
      m_trade.PositionClose(ticket);
      bool ok = Resultado("ZERAR (" + motivo + ")");
      m_ultimaFalhaZerar = ok ? 0 : TimeCurrent();
      return ok;
     }

   // Breakeven e trailing stop. Parametro 0 desliga o recurso. O stop so anda a favor.
   void              GerenciarStops(const int bePts, const int beFolgaPts,
                                    const int trailInicioPts, const int trailDistPts, const int trailPassoPts)
     {
      if(bePts <= 0 && trailInicioPts <= 0)
         return;
      if(!Selecionar())
         return;
      ulong ticket = (ulong)PositionGetInteger(POSITION_TICKET);
      int dir = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      double abertura = PositionGetDouble(POSITION_PRICE_OPEN);
      double sl = PositionGetDouble(POSITION_SL);
      double tp = PositionGetDouble(POSITION_TP);
      double atual = dir > 0 ? m_mercado.Bid() : m_mercado.Ask();
      if(atual <= 0)
         return;
      double ganho = (atual - abertura) * dir;
      double novo = sl;

      if(bePts > 0 && ganho >= m_mercado.Distancia(bePts))
        {
         double be = m_mercado.NormalizarPreco(abertura + dir * m_mercado.Distancia(beFolgaPts));
         if(novo == 0.0 || (be - novo) * dir > 0)
            novo = be;
        }
      if(trailInicioPts > 0 && ganho >= m_mercado.Distancia(trailInicioPts))
        {
         double tr = m_mercado.NormalizarPreco(atual - dir * m_mercado.Distancia(trailDistPts));
         double passo = m_mercado.Distancia(MathMax(trailPassoPts, 1));
         if(novo == 0.0 || (tr - novo) * dir >= passo)
            novo = tr;
        }
      if(MathAbs(novo - sl) < m_mercado.Tick() / 2.0)
         return;
      if((atual - novo) * dir <= 0)   // stop nao pode ficar do outro lado do preco
         return;
      m_trade.PositionModify(ticket, novo, tp);
      Resultado(StringFormat("AJUSTAR STOP %g -> %g", sl, novo));
     }
  };

#endif
