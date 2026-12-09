//+------------------------------------------------------------------+
//| Cardume - Journal.mqh                                             |
//| Diario de negocios em CSV, para auditoria e para o pipeline de    |
//| validacao em Python (Monte Carlo, benchmark aleatorio).           |
//|                                                                  |
//| Arquivo: MQL5\Files\Cardume\negocios_<SIMB>_<MAGIC>              |
//|          _<modo>.csv  (modo = live ou tester)                     |
//| Desligado durante otimizacao (muitos agentes no mesmo arquivo).   |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_JOURNAL_JOURNAL_MQH
#define CARDUME_JOURNAL_JOURNAL_MQH

#include "../Core/Defs.mqh"
#include "../Core/Logger.mqh"

class CDiario
  {
private:
   string            m_simbolo;
   ulong             m_magic;
   string            m_arquivo;
   bool              m_ativo;

public:
                     CDiario(void) : m_simbolo(""), m_magic(0), m_arquivo(""), m_ativo(false) {}

   void              Init(const string simbolo, const ulong magic, const bool ativo)
     {
      m_simbolo = simbolo;
      m_magic = magic;
      m_ativo = ativo && !MQLInfoInteger(MQL_OPTIMIZATION);
      string modo = MQLInfoInteger(MQL_TESTER) ? "tester" : "live";
      m_arquivo = StringFormat("%s\\negocios_%s_%I64u_%s.csv", CARDUME_PASTA, simbolo, magic, modo);
      if(m_ativo)
         CLog::Info("Diario de negocios: MQL5\\Files\\" + m_arquivo);
     }

   // Chame em OnTradeTransaction.
   void              Registrar(const MqlTradeTransaction &trans)
     {
      if(!m_ativo || trans.type != TRADE_TRANSACTION_DEAL_ADD || trans.deal == 0)
         return;
      if(!HistoryDealSelect(trans.deal))
         return;
      if(HistoryDealGetString(trans.deal, DEAL_SYMBOL) != m_simbolo)
         return;
      if((ulong)HistoryDealGetInteger(trans.deal, DEAL_MAGIC) != m_magic)
         return;

      int h = FileOpen(m_arquivo, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | CARDUME_ARQ_COMUM | FILE_SHARE_READ, ';');
      if(h == INVALID_HANDLE)
        {
         CLog::Erro("Nao foi possivel abrir o diario: " + IntegerToString(GetLastError()));
         return;
        }
      if(FileSize(h) == 0)
         FileWrite(h, "tempo", "tempo_msc", "negocio", "ordem", "posicao", "entrada", "tipo",
                   "volume", "preco", "resultado", "comissao", "swap", "taxa", "comentario");
      FileSeek(h, 0, SEEK_END);
      long entrada = HistoryDealGetInteger(trans.deal, DEAL_ENTRY);
      long tipo = HistoryDealGetInteger(trans.deal, DEAL_TYPE);
      FileWrite(h,
                TimeToString((datetime)HistoryDealGetInteger(trans.deal, DEAL_TIME), TIME_DATE | TIME_SECONDS),
                HistoryDealGetInteger(trans.deal, DEAL_TIME_MSC),
                trans.deal,
                HistoryDealGetInteger(trans.deal, DEAL_ORDER),
                HistoryDealGetInteger(trans.deal, DEAL_POSITION_ID),
                entrada == DEAL_ENTRY_IN ? "IN" : entrada == DEAL_ENTRY_OUT ? "OUT" : entrada == DEAL_ENTRY_INOUT ? "INOUT" : "OUT_BY",
                tipo == DEAL_TYPE_BUY ? "BUY" : tipo == DEAL_TYPE_SELL ? "SELL" : IntegerToString(tipo),
                DoubleToString(HistoryDealGetDouble(trans.deal, DEAL_VOLUME), 2),
                DoubleToString(HistoryDealGetDouble(trans.deal, DEAL_PRICE), (int)SymbolInfoInteger(m_simbolo, SYMBOL_DIGITS)),
                DoubleToString(HistoryDealGetDouble(trans.deal, DEAL_PROFIT), 2),
                DoubleToString(HistoryDealGetDouble(trans.deal, DEAL_COMMISSION), 2),
                DoubleToString(HistoryDealGetDouble(trans.deal, DEAL_SWAP), 2),
                DoubleToString(HistoryDealGetDouble(trans.deal, DEAL_FEE), 2),
                HistoryDealGetString(trans.deal, DEAL_COMMENT));
      FileClose(h);
     }
  };

#endif
