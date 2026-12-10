//+------------------------------------------------------------------+
//| CardumeExportarTicks.mq5                                          |
//| Baixa da corretora o historico de ticks de um contrato e grava    |
//| um CSV por dia, no mesmo formato do CardumeColetor:               |
//|   MQL5\Files\Cardume\historico\<SIMBOLO>\ticks_AAAAMMDD.csv       |
//|   time_msc;bid;ask;last;volume;flags                              |
//|                                                                  |
//| Para que serve: o Coletor so grava daqui para frente. Este script |
//| recupera o que a corretora ainda guarda (no WIN, em geral so os   |
//| meses recentes do contrato vigente). Dias ja exportados sao       |
//| pulados, entao pode rodar de novo para continuar.                 |
//|                                                                  |
//| Use no contrato (ex.: WINZ26), nao na serie continua: WIN$/WIN@   |
//| perdem o lado agressor (veja docs/DIAGNOSTICO.md).                |
//| Nao opera. Licenca: GPL-3.0                                       |
//+------------------------------------------------------------------+
#property copyright   "Contribuidores do Cardume - GPL-3.0"
#property version     "1.00"
#property description "Exporta o historico de ticks da corretora, um CSV por dia. Nao opera."
#property script_show_inputs

#include "../../Include/Cardume/Core/Defs.mqh"
#include "../../Include/Cardume/Core/Logger.mqh"

input string   InpSimbolo        = "";                   // Simbolo (vazio = simbolo do grafico)
input datetime InpDe             = D'2026.01.01';        // Primeiro dia
input datetime InpAte            = 0;                    // Ultimo dia (0 = ontem)
input bool     InpSoNegocios     = false;                // Gravar so negocios (sem mudancas de bid/ask)
input int      InpEsperaMaxSeg   = 60;                   // Espera maxima pela corretora, por dia (s)
input bool     InpFecharTerminal = false;                // Fechar o terminal ao terminar (uso por linha de comando)

//+------------------------------------------------------------------+
// Copia os ticks de um dia, esperando a corretora mandar o historico.
int CopiarDia(const string sim, const datetime dia, MqlTick &ticks[])
  {
   ulong de  = (ulong)dia * 1000;
   ulong ate = (ulong)(dia + 86400) * 1000 - 1;
   uint modo = InpSoNegocios ? COPY_TICKS_TRADE : COPY_TICKS_ALL;
   uint inicio = GetTickCount();
   while(!IsStopped())
     {
      ResetLastError();
      int n = CopyTicksRange(sim, ticks, modo, de, ate);
      int err = GetLastError();
      // Sem erro de sincronizacao = resposta definitiva (inclusive 0 em feriado).
      if(n >= 0 && err != ERR_HISTORY_TIMEOUT && err != ERR_HISTORY_LOAD_ERRORS)
         return n;
      if(GetTickCount() - inicio > (uint)InpEsperaMaxSeg * 1000)
        {
         CLog::Aviso(StringFormat("%s: corretora nao respondeu em %d s (erro %d).",
                                  TimeToString(dia, TIME_DATE), InpEsperaMaxSeg, err));
         return -1;
        }
      Sleep(500);
     }
   return -1;
  }

//+------------------------------------------------------------------+
bool GravarDia(const string sim, const datetime dia, const MqlTick &ticks[], const int n, const int dig)
  {
   string nome = StringFormat("%s\\historico\\%s\\ticks_%s.csv", CARDUME_PASTA, sim,
                              StringSubstr(TimeToString(dia, TIME_DATE), 0, 4)
                              + StringSubstr(TimeToString(dia, TIME_DATE), 5, 2)
                              + StringSubstr(TimeToString(dia, TIME_DATE), 8, 2));
   string tmp = nome + ".parcial";
   int h = FileOpen(tmp, FILE_WRITE | FILE_TXT | FILE_ANSI | CARDUME_ARQ_COMUM);
   if(h == INVALID_HANDLE)
     {
      CLog::Erro("Nao foi possivel criar " + tmp + " erro " + IntegerToString(GetLastError()));
      return false;
     }
   FileWriteString(h, "time_msc;bid;ask;last;volume;flags\r\n");
   for(int i = 0; i < n; i++)
      FileWriteString(h, StringFormat("%I64d;%s;%s;%s;%s;%u\r\n", ticks[i].time_msc,
                                      DoubleToString(ticks[i].bid, dig), DoubleToString(ticks[i].ask, dig),
                                      DoubleToString(ticks[i].last, dig), DoubleToString(ticks[i].volume_real, 2),
                                      ticks[i].flags));
   FileClose(h);
   // So vira o arquivo final depois de completo: um dia interrompido nao fica pela metade.
   return FileMove(tmp, CARDUME_ARQ_COMUM, nome, CARDUME_ARQ_COMUM | FILE_REWRITE);
  }

//+------------------------------------------------------------------+
bool JaExportado(const string sim, const datetime dia)
  {
   string d = TimeToString(dia, TIME_DATE);
   string nome = StringFormat("%s\\historico\\%s\\ticks_%s%s%s.csv", CARDUME_PASTA, sim,
                              StringSubstr(d, 0, 4), StringSubstr(d, 5, 2), StringSubstr(d, 8, 2));
   return FileIsExist(nome, CARDUME_ARQ_COMUM);
  }

//+------------------------------------------------------------------+
// Rodando pela linha de comando, o script pode comecar antes de o
// terminal conectar na corretora: espera ate 2 minutos.
bool EsperarConexao(const string sim)
  {
   for(int i = 0; i < 240 && !IsStopped(); i++)
     {
      bool conectado = (bool)TerminalInfoInteger(TERMINAL_CONNECTED);
      // SymbolSelect pode falhar (erro 4306) com a Observacao do Mercado cheia;
      // basta o simbolo ja estar nela.
      bool selecionado = (bool)SymbolInfoInteger(sim, SYMBOL_SELECT) || SymbolSelect(sim, true);
      double ponto = SymbolInfoDouble(sim, SYMBOL_POINT);
      if(conectado && selecionado && ponto > 0)
         return true;
      if(i % 20 == 0)
         CLog::Info(StringFormat("Esperando a corretora: conectado=%d simbolo=%d ponto=%g erro=%d",
                                 conectado, selecionado, ponto, GetLastError()));
      Sleep(500);
     }
   CLog::Info(StringFormat("Desisti: IsStopped=%d", IsStopped()));
   return false;
  }

//+------------------------------------------------------------------+
void Exportar(void)
  {
   string sim = (InpSimbolo == "") ? _Symbol : InpSimbolo;
   if(!EsperarConexao(sim))
     {
      CLog::Erro("Sem conexao com a corretora ou simbolo nao encontrado: " + sim);
      return;
     }
   int dig = (int)SymbolInfoInteger(sim, SYMBOL_DIGITS);
   datetime de = InpDe - InpDe % 86400;
   datetime ate = (InpAte > 0) ? InpAte - InpAte % 86400 : TimeCurrent() - TimeCurrent() % 86400 - 86400;
   CLog::Info(StringFormat("Exportando ticks de %s, %s a %s, para MQL5\\Files\\%s\\historico\\%s",
                           sim, TimeToString(de, TIME_DATE), TimeToString(ate, TIME_DATE), CARDUME_PASTA, sim));

   MqlTick ticks[];
   int dias = 0, vazios = 0, pulados = 0, falhas = 0;
   long total = 0;
   for(datetime dia = de; dia <= ate && !IsStopped(); dia += 86400)
     {
      MqlDateTime s;
      TimeToStruct(dia, s);
      if(s.day_of_week == 0 || s.day_of_week == 6)
         continue;
      if(JaExportado(sim, dia))
        {
         pulados++;
         continue;
        }
      int n = CopiarDia(sim, dia, ticks);
      if(n < 0)
        {
         falhas++;
         continue;
        }
      if(n == 0)
        {
         vazios++;
         continue;
        }
      int lado = 0;
      for(int i = 0; i < n; i++)
        {
         bool c = (ticks[i].flags & TICK_FLAG_BUY) != 0, v = (ticks[i].flags & TICK_FLAG_SELL) != 0;
         if(c != v)
            lado++;
        }
      if(!GravarDia(sim, dia, ticks, n, dig))
        {
         falhas++;
         continue;
        }
      dias++;
      total += n;
      CLog::Info(StringFormat("%s: %d ticks, %d com lado agressor unico", TimeToString(dia, TIME_DATE), n, lado));
     }
   CLog::Info(StringFormat("Fim: %d dia(s) gravados (%I64d ticks), %d sem ticks, %d ja existiam, %d falha(s).",
                           dias, total, vazios, pulados, falhas));
  }
//+------------------------------------------------------------------+

//+------------------------------------------------------------------+
void OnStart(void)
  {
   Exportar();
   if(InpFecharTerminal)
      TerminalClose(0);
  }
//+------------------------------------------------------------------+
