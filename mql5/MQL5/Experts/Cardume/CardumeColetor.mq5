//+------------------------------------------------------------------+
//| CardumeColetor.mq5                                                |
//| Gravador permanente de ticks (com flags de agressao) e do book.   |
//|                                                                  |
//| Por que existe: o MT5 NAO guarda historico do book e o tester     |
//| nao o reproduz. Sem gravar desde ja, nunca teremos dados para     |
//| testar OBI/OFI/microprice no WIN. Deixe este EA ligado todo dia   |
//| (conta demo serve), num grafico separado do robo.                 |
//|                                                                  |
//| NAO envia ordens. So roda ao vivo (o tester nao tem book).        |
//|                                                                  |
//| Saida (MQL5\Files\Cardume\dados\<SIMBOLO>\):                      |
//|   ticks_AAAAMMDD.csv : time_msc;bid;ask;last;volume;flags         |
//|   book_AAAAMMDD.csv  : local_msc;tick_msc;bid1;vbid1;...;ask1;... |
//| Formato detalhado em docs/COLETOR.md.                             |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#property copyright   "Contribuidores do Cardume - GPL-3.0"
#property version     "1.00"
#property description "Cardume Coletor: grava ticks (com agressor) e book em CSV. Nao opera."

#include "../../Include/Cardume/Core/Defs.mqh"
#include "../../Include/Cardume/Core/Logger.mqh"
#include "../../Include/Cardume/Core/TimeUtils.mqh"

input string InpSimbolo     = "";     // Simbolo (vazio = simbolo do grafico)
input bool   InpGravarTicks = true;   // Gravar ticks
input bool   InpGravarBook  = true;   // Gravar book
input int    InpNiveisBook  = 10;     // Niveis do book por lado
input int    InpIntervaloMs = 250;    // Intervalo de leitura de ticks (ms)

//--- Arquivo texto com rotacao diaria ---------------------------------
class CArquivoDiario
  {
private:
   string            m_prefixo;
   string            m_simbolo;
   string            m_cabecalho;
   string            m_dia;
   int               m_h;

public:
                     CArquivoDiario(void) : m_prefixo(""), m_simbolo(""), m_cabecalho(""), m_dia(""), m_h(INVALID_HANDLE) {}
                    ~CArquivoDiario(void) { Fechar(); }

   void              Config(const string prefixo, const string simbolo, const string cabecalho)
     {
      m_prefixo = prefixo;
      m_simbolo = simbolo;
      m_cabecalho = cabecalho;
     }

   bool              Garantir(const datetime t)
     {
      string dia = CardDataArquivo(t);
      if(dia == m_dia && m_h != INVALID_HANDLE)
         return true;
      Fechar();
      string nome = StringFormat("%s\\dados\\%s\\%s_%s.csv", CARDUME_PASTA, m_simbolo, m_prefixo, dia);
      m_h = FileOpen(nome, FILE_READ | FILE_WRITE | FILE_TXT | FILE_ANSI | CARDUME_ARQ_COMUM | FILE_SHARE_READ);
      if(m_h == INVALID_HANDLE)
        {
         CLog::Erro("Nao foi possivel abrir " + nome + " erro " + IntegerToString(GetLastError()));
         return false;
        }
      if(FileSize(m_h) == 0)
         FileWriteString(m_h, m_cabecalho + "\r\n");
      FileSeek(m_h, 0, SEEK_END);
      m_dia = dia;
      CLog::Info("Gravando em MQL5\\Files\\" + nome);
      return true;
     }

   void              Escrever(const datetime t, const string linha)
     {
      if(Garantir(t))
         FileWriteString(m_h, linha + "\r\n");
     }

   void              Descarregar(void) { if(m_h != INVALID_HANDLE) FileFlush(m_h); }

   void              Fechar(void)
     {
      if(m_h != INVALID_HANDLE)
         FileClose(m_h);
      m_h = INVALID_HANDLE;
      m_dia = "";
     }
  };

//--- Estado -----------------------------------------------------------
string          g_sim;
int             g_dig;
CArquivoDiario  g_arqTicks;
CArquivoDiario  g_arqBook;
ulong           g_ultimoMsc = 0;   // time_msc do ultimo tick gravado
int             g_jaGravadosNoMsc = 0; // quantos ticks com esse mesmo time_msc ja foram gravados
string          g_ultimoBook = "";
datetime        g_ancoraLocal;
ulong           g_ancoraUs;
long            g_ticksGravados = 0;
long            g_booksGravados = 0;

string GvMsc(void)  { return "CARDUME_COL_" + g_sim + "_MSC"; }
string GvQtd(void)  { return "CARDUME_COL_" + g_sim + "_QTD"; }

long AgoraLocalMsc(void)
  {
   return (long)g_ancoraLocal * 1000 + (long)((GetMicrosecondCount() - g_ancoraUs) / 1000);
  }

//+------------------------------------------------------------------+
int OnInit(void)
  {
   if(MQLInfoInteger(MQL_TESTER))
     {
      CLog::Erro("O coletor so roda ao vivo: o Strategy Tester nao tem book.");
      return INIT_FAILED;
     }
   g_sim = (InpSimbolo == "") ? _Symbol : InpSimbolo;
   if(!SymbolSelect(g_sim, true))
     {
      CLog::Erro("Simbolo nao encontrado: " + g_sim);
      return INIT_FAILED;
     }
   g_dig = (int)SymbolInfoInteger(g_sim, SYMBOL_DIGITS);
   g_ancoraLocal = TimeLocal();
   g_ancoraUs = GetMicrosecondCount();

   g_arqTicks.Config("ticks", g_sim, "time_msc;bid;ask;last;volume;flags");
   string cab = "local_msc;tick_msc";
   for(int i = 1; i <= InpNiveisBook; i++)
      cab += StringFormat(";bid%d;vbid%d", i, i);
   for(int i = 1; i <= InpNiveisBook; i++)
      cab += StringFormat(";ask%d;vask%d", i, i);
   g_arqBook.Config("book", g_sim, cab);

   // Retoma de onde parou hoje (evita buracos e duplicatas apos reinicio).
   datetime hoje = CardInicioDoDia(TimeCurrent());
   if(GlobalVariableCheck(GvMsc()) && (datetime)(GlobalVariableGet(GvMsc()) / 1000.0) >= hoje)
     {
      g_ultimoMsc = (ulong)GlobalVariableGet(GvMsc());
      g_jaGravadosNoMsc = (int)GlobalVariableGet(GvQtd());
      CLog::Info("Retomando coleta de ticks a partir de " + TimeToString((datetime)(g_ultimoMsc / 1000), TIME_DATE | TIME_SECONDS));
     }
   else
     {
      g_ultimoMsc = (ulong)TimeCurrent() * 1000;
      g_jaGravadosNoMsc = 0;
     }

   if(InpGravarBook && !MarketBookAdd(g_sim))
      CLog::Aviso("MarketBookAdd falhou: a corretora pode nao enviar book para " + g_sim);

   EventSetMillisecondTimer(MathMax(InpIntervaloMs, 50));
   CLog::Info(StringFormat("Coletor ativo em %s | ticks=%s | book=%s (%d niveis)", g_sim,
                           InpGravarTicks ? "sim" : "nao", InpGravarBook ? "sim" : "nao", InpNiveisBook));
   return INIT_SUCCEEDED;
  }

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   EventKillTimer();
   if(InpGravarBook)
      MarketBookRelease(g_sim);
   g_arqTicks.Fechar();
   g_arqBook.Fechar();
   CLog::Info(StringFormat("Coletor encerrado: %I64d ticks e %I64d snapshots de book nesta sessao.", g_ticksGravados, g_booksGravados));
   Comment("");
  }

//+------------------------------------------------------------------+
void ColetarTicks(void)
  {
   MqlTick ticks[];
   int n = CopyTicksRange(g_sim, ticks, COPY_TICKS_ALL, g_ultimoMsc, 0);
   if(n <= 0)
      return;
   // Os primeiros ticks com time_msc == g_ultimoMsc ja foram gravados na leitura anterior.
   int pular = 0;
   while(pular < n && pular < g_jaGravadosNoMsc && (ulong)ticks[pular].time_msc == g_ultimoMsc)
      pular++;
   for(int i = pular; i < n; i++)
     {
      MqlTick t = ticks[i];
      string linha = StringFormat("%I64d;%s;%s;%s;%s;%u", t.time_msc,
                                  DoubleToString(t.bid, g_dig), DoubleToString(t.ask, g_dig),
                                  DoubleToString(t.last, g_dig), DoubleToString(t.volume_real, 2), t.flags);
      g_arqTicks.Escrever((datetime)(t.time_msc / 1000), linha);
      if((ulong)t.time_msc == g_ultimoMsc)
         g_jaGravadosNoMsc++;
      else
        {
         g_ultimoMsc = (ulong)t.time_msc;
         g_jaGravadosNoMsc = 1;
        }
      g_ticksGravados++;
     }
   GlobalVariableSet(GvMsc(), (double)g_ultimoMsc);
   GlobalVariableSet(GvQtd(), g_jaGravadosNoMsc);
  }

//+------------------------------------------------------------------+
void OnTimer(void)
  {
   if(InpGravarTicks)
      ColetarTicks();
   static uint ultimoFlush = 0;
   if(GetTickCount() - ultimoFlush > 5000)
     {
      g_arqTicks.Descarregar();
      g_arqBook.Descarregar();
      ultimoFlush = GetTickCount();
      Comment(StringFormat("Cardume Coletor | %s\nTicks gravados: %I64d\nBook (snapshots): %I64d",
                           g_sim, g_ticksGravados, g_booksGravados));
     }
  }

//+------------------------------------------------------------------+
//| Book: grava os N melhores niveis de cada lado quando mudam.       |
//| MarketBookGet devolve do maior para o menor preco: primeiro as    |
//| ofertas de venda (asks), depois as de compra (bids).              |
//+------------------------------------------------------------------+
void OnBookEvent(const string &symbol)
  {
   if(!InpGravarBook || symbol != g_sim)
      return;
   MqlBookInfo book[];
   if(!MarketBookGet(g_sim, book))
      return;
   int n = ArraySize(book);
   double bidP[], bidV[], askP[], askV[];
   ArrayResize(bidP, InpNiveisBook);
   ArrayResize(bidV, InpNiveisBook);
   ArrayResize(askP, InpNiveisBook);
   ArrayResize(askV, InpNiveisBook);
   ArrayInitialize(bidP, 0);
   ArrayInitialize(bidV, 0);
   ArrayInitialize(askP, 0);
   ArrayInitialize(askV, 0);
   int nb = 0;
   for(int i = 0; i < n && nb < InpNiveisBook; i++)          // bids: do melhor (maior) para baixo
      if(book[i].type == BOOK_TYPE_BUY || book[i].type == BOOK_TYPE_BUY_MARKET)
        {
         bidP[nb] = book[i].price;
         bidV[nb] = book[i].volume_real;
         nb++;
        }
   int na = 0;
   for(int i = n - 1; i >= 0 && na < InpNiveisBook; i--)     // asks: do melhor (menor) para cima
      if(book[i].type == BOOK_TYPE_SELL || book[i].type == BOOK_TYPE_SELL_MARKET)
        {
         askP[na] = book[i].price;
         askV[na] = book[i].volume_real;
         na++;
        }
   string corpo = "";
   for(int k = 0; k < InpNiveisBook; k++)
      corpo += ";" + DoubleToString(bidP[k], g_dig) + ";" + DoubleToString(bidV[k], 0);
   for(int k = 0; k < InpNiveisBook; k++)
      corpo += ";" + DoubleToString(askP[k], g_dig) + ";" + DoubleToString(askV[k], 0);
   if(corpo == g_ultimoBook)
      return;                                                // nada mudou nos N niveis
   g_ultimoBook = corpo;
   MqlTick ref;
   long tickMsc = SymbolInfoTick(g_sim, ref) ? ref.time_msc : 0;
   g_arqBook.Escrever(TimeCurrent(), StringFormat("%I64d;%I64d", AgoraLocalMsc(), tickMsc) + corpo);
   g_booksGravados++;
  }
//+------------------------------------------------------------------+
