//+------------------------------------------------------------------+
//| Cardume - OptimizationExport.mqh                                  |
//| Exporta o resultado DIARIO de cada passe de otimizacao.           |
//|                                                                  |
//| Por que: o risco de overfitting (PBO/CSCV) e o Sharpe deflacionado|
//| precisam da serie diaria de TODAS as variantes testadas, nao so   |
//| da melhor. O relatorio padrao do MT5 nao entrega isso.            |
//|                                                                  |
//| Como funciona:                                                    |
//|  - cada agente, em OnTester, soma o resultado por dia e envia um  |
//|    "frame" ao terminal (FrameAdd);                                |
//|  - o terminal, em OnTesterPass, grava os frames em CSV:           |
//|    MQL5\Files\Cardume\otimizacao_<SIMB>_<data>_passes.csv         |
//|    MQL5\Files\Cardume\otimizacao_<SIMB>_<data>_diario.csv         |
//|  - python/cardume_validacao le esses arquivos (veja docs).        |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_TESTER_OPTIMIZATIONEXPORT_MQH
#define CARDUME_TESTER_OPTIMIZATIONEXPORT_MQH

#include "../Core/Defs.mqh"
#include "../Core/Logger.mqh"
#include "../Core/TimeUtils.mqh"

#define CARD_FRAME_NOME "cardume_diario"
#define CARD_FRAME_ID   1

// Lado do agente: chame dentro de OnTester().
void CardEnviarFrameDiario(const string simbolo, const ulong magic)
  {
   if(!HistorySelect(0, TimeCurrent() + 60))
      return;
   datetime dias[];
   double resultados[];
   int n = 0;
   int total = HistoryDealsTotal();
   for(int i = 0; i < total; i++)
     {
      ulong t = HistoryDealGetTicket(i);
      if(t == 0)
         continue;
      if(HistoryDealGetString(t, DEAL_SYMBOL) != simbolo || (ulong)HistoryDealGetInteger(t, DEAL_MAGIC) != magic)
         continue;
      double r = HistoryDealGetDouble(t, DEAL_PROFIT) + HistoryDealGetDouble(t, DEAL_COMMISSION)
                 + HistoryDealGetDouble(t, DEAL_SWAP) + HistoryDealGetDouble(t, DEAL_FEE);
      datetime dia = CardInicioDoDia((datetime)HistoryDealGetInteger(t, DEAL_TIME));
      if(n > 0 && dias[n - 1] == dia)
         resultados[n - 1] += r;
      else
        {
         ArrayResize(dias, n + 1, 256);
         ArrayResize(resultados, n + 1, 256);
         dias[n] = dia;
         resultados[n] = r;
         n++;
        }
     }
   // Empacota como [dia1, resultado1, dia2, resultado2, ...]
   double dados[];
   ArrayResize(dados, n * 2);
   for(int k = 0; k < n; k++)
     {
      dados[2 * k] = (double)dias[k];
      dados[2 * k + 1] = resultados[k];
     }
   if(n == 0)
     {
      ArrayResize(dados, 1);
      dados[0] = 0;   // FrameAdd exige array nao vazio; passe sem negocios
     }
   FrameAdd(CARD_FRAME_NOME, CARD_FRAME_ID, TesterStatistics(STAT_PROFIT), dados);
  }

// Lado do terminal: estado da gravacao.
class CExportadorOtimizacao
  {
private:
   int               m_hPasses;
   int               m_hDiario;
   long              m_passes;

public:
                     CExportadorOtimizacao(void) : m_hPasses(INVALID_HANDLE), m_hDiario(INVALID_HANDLE), m_passes(0) {}

   void              Iniciar(const string simbolo)
     {
      MqlDateTime d;
      TimeToStruct(TimeLocal(), d);
      string base = StringFormat("%s\\otimizacao_%s_%04d%02d%02d_%02d%02d", CARDUME_PASTA, simbolo,
                                 d.year, d.mon, d.day, d.hour, d.min);
      m_hPasses = FileOpen(base + "_passes.csv", FILE_WRITE | FILE_CSV | FILE_ANSI | CARDUME_ARQ_COMUM, ';');
      m_hDiario = FileOpen(base + "_diario.csv", FILE_WRITE | FILE_CSV | FILE_ANSI | CARDUME_ARQ_COMUM, ';');
      if(m_hPasses == INVALID_HANDLE || m_hDiario == INVALID_HANDLE)
        {
         CLog::Erro("Nao foi possivel criar os arquivos de otimizacao: " + IntegerToString(GetLastError()));
         return;
        }
      FileWrite(m_hPasses, "passe", "lucro_liquido", "parametros");
      FileWrite(m_hDiario, "passe", "dia", "resultado");
      CLog::Info("Exportando passes para MQL5\\Files\\" + base + "_*.csv");
     }

   void              ProcessarFrames(void)
     {
      if(m_hPasses == INVALID_HANDLE || m_hDiario == INVALID_HANDLE)
         return;
      ulong passe;
      string nome;
      long id;
      double valor;
      double dados[];
      while(FrameNext(passe, nome, id, valor, dados))
        {
         if(nome != CARD_FRAME_NOME || id != CARD_FRAME_ID)
            continue;
         string params[];
         uint qtd = 0;
         string texto = "";
         if(FrameInputs(passe, params, qtd))
            for(uint i = 0; i < qtd; i++)
               texto += (i == 0 ? "" : "|") + params[i];
         FileWrite(m_hPasses, passe, DoubleToString(valor, 2), texto);
         int n = ArraySize(dados) / 2;
         for(int k = 0; k < n; k++)
            FileWrite(m_hDiario, passe, TimeToString((datetime)dados[2 * k], TIME_DATE), DoubleToString(dados[2 * k + 1], 2));
         m_passes++;
        }
     }

   void              Finalizar(void)
     {
      ProcessarFrames();
      if(m_hPasses != INVALID_HANDLE)
         FileClose(m_hPasses);
      if(m_hDiario != INVALID_HANDLE)
         FileClose(m_hDiario);
      m_hPasses = INVALID_HANDLE;
      m_hDiario = INVALID_HANDLE;
      CLog::Info(StringFormat("Otimizacao exportada: %I64d passes.", m_passes));
     }
  };

#endif
