//+------------------------------------------------------------------+
//| Cardume - RiskManager.mqh                                         |
//| Gestao de risco diaria (kill switch).                             |
//|                                                                  |
//| O estado do dia e SEMPRE recalculado a partir do historico de     |
//| negocios da conta (filtrado por simbolo + magic). Por isso ele    |
//| sobrevive a reinicio do terminal, queda de internet ou troca de   |
//| grafico: se a perda maxima foi atingida, continua bloqueado.      |
//|                                                                  |
//| Bloqueios:                                                        |
//|  - perda maxima do dia (fechado + aberto) em R$                   |
//|  - meta do dia em R$ (opcional)                                   |
//|  - numero maximo de entradas no dia                               |
//|  - numero maximo de perdas seguidas                               |
//|  - parada manual: variavel global CARDUME_PARAR != 0              |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_RISK_RISKMANAGER_MQH
#define CARDUME_RISK_RISKMANAGER_MQH

#include "../Core/Defs.mqh"
#include "../Core/Logger.mqh"
#include "../Core/TimeUtils.mqh"

class CGestorRisco
  {
private:
   string            m_simbolo;
   ulong             m_magic;
   double            m_perdaMaxDia;     // R$, > 0
   double            m_metaDia;         // R$, 0 = desligado
   int               m_maxEntradas;     // 0 = sem limite
   int               m_maxPerdasSeguidas; // 0 = sem limite

   double            m_resultadoFechado;
   double            m_resultadoAberto;
   int               m_entradasHoje;
   int               m_perdasSeguidas;

   static bool       EhSaida(const long entrada)
     {
      return entrada == DEAL_ENTRY_OUT || entrada == DEAL_ENTRY_INOUT || entrada == DEAL_ENTRY_OUT_BY;
     }

public:
                     CGestorRisco(void) : m_simbolo(""), m_magic(0), m_perdaMaxDia(0), m_metaDia(0),
                     m_maxEntradas(0), m_maxPerdasSeguidas(0), m_resultadoFechado(0),
                     m_resultadoAberto(0), m_entradasHoje(0), m_perdasSeguidas(0) {}

   bool              Init(const string simbolo, const ulong magic, const double perdaMaxDia,
                          const double metaDia, const int maxEntradas, const int maxPerdasSeguidas)
     {
      m_simbolo = simbolo;
      m_magic = magic;
      m_perdaMaxDia = perdaMaxDia;
      m_metaDia = metaDia;
      m_maxEntradas = maxEntradas;
      m_maxPerdasSeguidas = maxPerdasSeguidas;
      if(m_perdaMaxDia <= 0)
        {
         CLog::Erro("Perda maxima diaria precisa ser maior que zero. Sem ela o Cardume nao opera.");
         return false;
        }
      CLog::Info(StringFormat("Risco: perda max dia R$ %.2f | meta R$ %.2f | max entradas %d | max perdas seguidas %d",
                              m_perdaMaxDia, m_metaDia, m_maxEntradas, m_maxPerdasSeguidas));
      return true;
     }

   // Recalcula o dia a partir do historico. resultadoAberto = P/L flutuante da posicao do robo.
   void              Atualizar(const datetime agora, const double resultadoAberto)
     {
      m_resultadoAberto  = resultadoAberto;
      m_resultadoFechado = 0;
      m_entradasHoje     = 0;
      m_perdasSeguidas   = 0;
      if(!HistorySelect(CardInicioDoDia(agora), agora + 60))
         return;
      int total = HistoryDealsTotal();
      for(int i = 0; i < total; i++)
        {
         ulong t = HistoryDealGetTicket(i);
         if(t == 0)
            continue;
         if(HistoryDealGetString(t, DEAL_SYMBOL) != m_simbolo)
            continue;
         if((ulong)HistoryDealGetInteger(t, DEAL_MAGIC) != m_magic)
            continue;
         long entrada = HistoryDealGetInteger(t, DEAL_ENTRY);
         double lucro = HistoryDealGetDouble(t, DEAL_PROFIT);
         double custos = HistoryDealGetDouble(t, DEAL_COMMISSION) + HistoryDealGetDouble(t, DEAL_SWAP)
                         + HistoryDealGetDouble(t, DEAL_FEE);
         m_resultadoFechado += lucro + custos;
         if(entrada == DEAL_ENTRY_IN || entrada == DEAL_ENTRY_INOUT)
            m_entradasHoje++;
         if(EhSaida(entrada))
           {
            if(lucro + custos < 0)
               m_perdasSeguidas++;
            else
               if(lucro + custos > 0)
                  m_perdasSeguidas = 0;
           }
        }
     }

   double            ResultadoDia(void) const { return m_resultadoFechado + m_resultadoAberto; }
   int               EntradasHoje(void) const { return m_entradasHoje; }
   int               PerdasSeguidas(void) const { return m_perdasSeguidas; }

   bool              PerdaMaximaAtingida(void) const { return ResultadoDia() <= -m_perdaMaxDia; }
   bool              MetaAtingida(void) const { return m_metaDia > 0 && ResultadoDia() >= m_metaDia; }

   // Botao de parada manual: variavel global CARDUME_PARAR com valor diferente de zero.
   static bool       ParadaManual(void)
     {
      return GlobalVariableCheck(CARDUME_GV_PARAR) && GlobalVariableGet(CARDUME_GV_PARAR) != 0.0;
     }

   // Pode abrir uma posicao nova? Se nao, motivo explica.
   bool              PodeAbrir(string &motivo) const
     {
      if(ParadaManual())
        { motivo = "parada manual ativa"; return false; }
      if(PerdaMaximaAtingida())
        { motivo = StringFormat("perda maxima do dia atingida (R$ %.2f)", ResultadoDia()); return false; }
      if(MetaAtingida())
        { motivo = StringFormat("meta do dia atingida (R$ %.2f)", ResultadoDia()); return false; }
      if(m_maxEntradas > 0 && m_entradasHoje >= m_maxEntradas)
        { motivo = StringFormat("limite de %d entradas no dia", m_maxEntradas); return false; }
      if(m_maxPerdasSeguidas > 0 && m_perdasSeguidas >= m_maxPerdasSeguidas)
        { motivo = StringFormat("%d perdas seguidas", m_perdasSeguidas); return false; }
      motivo = "";
      return true;
     }

   string            Resumo(void) const
     {
      return StringFormat("Dia: R$ %.2f (fechado %.2f + aberto %.2f) | entradas %d | perdas seguidas %d",
                          ResultadoDia(), m_resultadoFechado, m_resultadoAberto, m_entradasHoje, m_perdasSeguidas);
     }
  };

#endif
