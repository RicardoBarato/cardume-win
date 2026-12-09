//+------------------------------------------------------------------+
//| CardumeDiagFlags.mq5                                              |
//| Experimento da Fase 0: o feed da SUA corretora entrega o lado     |
//| agressor? E o Strategy Tester preserva essas flags?               |
//|                                                                  |
//| Como usar (veja docs/DIAGNOSTICO.md):                             |
//|  1. AO VIVO: anexe a um grafico do WIN. Ele analisa os ultimos N  |
//|     dias e grava o resultado.                                     |
//|  2. NO TESTER: rode o MESMO periodo em "Cada tick baseado em      |
//|     ticks reais". Ele analisa dia a dia.                          |
//|  3. Compare os dois CSVs. Se compra/venda baterem, delta e CVD    |
//|     podem ser backtestados com confianca (Fase 2).                |
//|                                                                  |
//| Saida: MQL5\Files\Cardume\diag_flags_<SIMBOLO>.csv                |
//| NAO envia ordens.                                                 |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#property copyright   "Contribuidores do Cardume - GPL-3.0"
#property version     "1.00"
#property description "Cardume DiagFlags: mede as flags de agressao do feed (ao vivo e no tester). Nao opera."

#include "../../Include/Cardume/Core/Defs.mqh"
#include "../../Include/Cardume/Core/Logger.mqh"
#include "../../Include/Cardume/Core/TimeUtils.mqh"
#include "../../Include/Cardume/Flow/TickClassifier.mqh"

input int InpDiasAoVivo = 5;   // Ao vivo: quantos dias passados analisar

datetime g_diaAtual = 0;

//+------------------------------------------------------------------+
void AnalisarDia(const datetime dia, const datetime ate)
  {
   ulong de = (ulong)dia * 1000;
   ulong para = (ulong)ate * 1000 - 1;
   MqlTick ticks[];
   int n = CopyTicksRange(_Symbol, ticks, COPY_TICKS_ALL, de, para);
   if(n <= 0)
     {
      CLog::Info(StringFormat("%s: sem ticks (n=%d, erro %d)", TimeToString(dia, TIME_DATE), n, GetLastError()));
      return;
     }
   SCardContagemFluxo c;
   c.Zerar();
   for(int i = 0; i < n; i++)
      c.Adicionar(ticks[i]);

   string modo = MQLInfoInteger(MQL_TESTER) ? "tester" : "live";
   long negocios = c.compra + c.venda + c.indefinido + c.semLado;
   double pctLado = negocios > 0 ? 100.0 * (c.compra + c.venda) / negocios : 0.0;
   CLog::Info(StringFormat("%s [%s] ticks=%d negocios=%I64d compra=%I64d venda=%I64d indefinido=%I64d sem_lado=%I64d "
                           "| %.1f%% dos negocios com lado | delta=%.0f | flags: %s",
                           TimeToString(dia, TIME_DATE), modo, n, negocios, c.compra, c.venda, c.indefinido,
                           c.semLado, pctLado, c.Delta(), c.HistogramaTexto()));

   string nome = StringFormat("%s\\diag_flags_%s.csv", CARDUME_PASTA, _Symbol);
   int h = FileOpen(nome, FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | CARDUME_ARQ_COMUM | FILE_SHARE_READ, ';');
   if(h == INVALID_HANDLE)
     {
      CLog::Erro("Nao foi possivel abrir " + nome + " erro " + IntegerToString(GetLastError()));
      return;
     }
   if(FileSize(h) == 0)
      FileWrite(h, "modo", "dia", "ticks", "compra", "venda", "indefinido", "sem_lado", "nao_negocio",
                "vol_compra", "vol_venda", "vol_indefinido", "vol_sem_lado", "delta", "pct_com_lado", "histograma_flags");
   FileSeek(h, 0, SEEK_END);
   FileWrite(h, modo, TimeToString(dia, TIME_DATE), n, c.compra, c.venda, c.indefinido, c.semLado, c.naoNegocio,
             DoubleToString(c.volCompra, 0), DoubleToString(c.volVenda, 0), DoubleToString(c.volIndefinido, 0),
             DoubleToString(c.volSemLado, 0), DoubleToString(c.Delta(), 0), DoubleToString(pctLado, 2),
             c.HistogramaTexto());
   FileClose(h);
  }

//+------------------------------------------------------------------+
int OnInit(void)
  {
   CLog::Info("DiagFlags em " + _Symbol + (MQLInfoInteger(MQL_TESTER) ? " (tester)" : " (ao vivo)"));
   if(!MQLInfoInteger(MQL_TESTER))
     {
      datetime hoje = CardInicioDoDia(TimeCurrent());
      for(int d = InpDiasAoVivo; d >= 1; d--)
        {
         datetime dia = hoje - d * 86400;
         MqlDateTime s;
         TimeToStruct(dia, s);
         if(s.day_of_week == 0 || s.day_of_week == 6)
            continue;
         AnalisarDia(dia, dia + 86400);
        }
      CLog::Info("Analise ao vivo concluida. Resultado em MQL5\\Files\\" + CARDUME_PASTA + "\\diag_flags_" + _Symbol + ".csv");
     }
   g_diaAtual = CardInicioDoDia(TimeCurrent());
   return INIT_SUCCEEDED;
  }

//+------------------------------------------------------------------+
void OnTick(void)
  {
   if(!MQLInfoInteger(MQL_TESTER))
      return;
   datetime dia = CardInicioDoDia(TimeCurrent());
   if(dia != g_diaAtual)
     {
      AnalisarDia(g_diaAtual, dia);    // dia anterior completo
      g_diaAtual = dia;
     }
  }

void OnDeinit(const int reason)
  {
   if(MQLInfoInteger(MQL_TESTER))
      AnalisarDia(g_diaAtual, TimeCurrent() + 1);   // ultimo dia do teste (parcial)
  }
//+------------------------------------------------------------------+
