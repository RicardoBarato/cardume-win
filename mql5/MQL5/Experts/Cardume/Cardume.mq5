//+------------------------------------------------------------------+
//| Cardume.mq5                                                       |
//| Robo open source para o mini indice (WIN) da B3 no MetaTrader 5.  |
//|                                                                  |
//| Fase 0: nucleo de seguranca + plugins de estrategia.              |
//| Estrategia padrao = Nenhuma (nao opera). Leia o README antes.     |
//|                                                                  |
//| AVISO: software experimental, sem garantia. Nao e recomendacao de |
//| investimento. Operar futuros envolve risco de perdas superiores   |
//| ao capital. Veja AVISO-LEGAL.md.                                  |
//|                                                                  |
//| Licenca: GPL-3.0 - Copyright (C) Contribuidores do Cardume        |
//+------------------------------------------------------------------+
#property copyright   "Contribuidores do Cardume - GPL-3.0"
#property version     "1.00"
#property description "Cardume: robo open source para o mini indice (WIN) da B3."
#property description "Fase 0: nucleo de seguranca. Estrategia padrao nao opera."
#property description "Software experimental, sem garantia. Nao e recomendacao de investimento."

#include "../../Include/Cardume/Core/Defs.mqh"
#include "../../Include/Cardume/Core/Logger.mqh"
#include "../../Include/Cardume/Core/TimeUtils.mqh"
#include "../../Include/Cardume/Market/Market.mqh"
#include "../../Include/Cardume/Session/Session.mqh"
#include "../../Include/Cardume/Risk/RiskManager.mqh"
#include "../../Include/Cardume/Execution/Executor.mqh"
#include "../../Include/Cardume/Journal/Journal.mqh"
#include "../../Include/Cardume/Tester/OptimizationExport.mqh"
#include "../../Include/Cardume/Strategies/StrategyBase.mqh"
#include "../../Include/Cardume/Strategies/StrategyNone.mqh"
#include "../../Include/Cardume/Strategies/StrategyRandom.mqh"

//--- Parametros -----------------------------------------------------
input group "=== Seguranca ==="
input bool                 InpPermitirContaReal   = false;        // Permitir operar em conta REAL
input ulong                InpMagic               = 26120900;     // Numero magico (identifica as ordens do robo)

input group "=== Estrategia ==="
input ENUM_CARD_ESTRATEGIA InpEstrategia          = CARD_EST_NENHUMA; // Estrategia
input ENUM_TIMEFRAMES      InpTimeframe           = PERIOD_M5;    // Timeframe da estrategia
input double               InpAleatProb           = 0.05;         // [Aleatoria] Probabilidade de entrar por barra
input int                  InpAleatSemente        = 42;           // [Aleatoria] Semente

input group "=== Ordens ==="
input double               InpContratos           = 1;            // Contratos por entrada
input int                  InpStopPts             = 300;          // Stop em pontos (OBRIGATORIO, > 0)
input int                  InpAlvoPts             = 600;          // Alvo em pontos (0 = sem alvo)
input int                  InpDesvioPts           = 15;           // Desvio maximo aceito na execucao (pontos)
input bool                 InpInverterNoOposto    = true;         // Zerar e inverter em sinal oposto

input group "=== Gestao da posicao ==="
input int                  InpBreakevenPts        = 0;            // Breakeven: ganho para acionar (0 = desligado)
input int                  InpBreakevenFolgaPts   = 10;           // Breakeven: folga acima da entrada
input int                  InpTrailInicioPts      = 0;            // Trailing: ganho para iniciar (0 = desligado)
input int                  InpTrailDistPts        = 200;          // Trailing: distancia do preco
input int                  InpTrailPassoPts       = 10;           // Trailing: passo minimo

input group "=== Risco diario (kill switch) ==="
input double               InpPerdaMaxDia         = 200.0;        // Perda maxima do dia em R$ (fechado + aberto)
input double               InpMetaDia             = 0.0;          // Meta do dia em R$ (0 = desligado)
input int                  InpMaxEntradasDia      = 5;            // Maximo de entradas no dia (0 = sem limite)
input int                  InpMaxPerdasSeguidas   = 3;            // Maximo de perdas seguidas (0 = sem limite)
input double               InpMaxContratos        = 2;            // Teto absoluto de contratos

input group "=== Horarios (servidor = B3). Confira a grade vigente! ==="
input string               InpInicio              = "09:15";      // Primeira entrada
input string               InpUltimaEntrada       = "17:30";      // Ultima entrada
input string               InpZeragem             = "18:10";      // Zeragem (dia normal)
input string               InpZeragemVencimento   = "17:45";      // Zeragem (dia de vencimento do WIN)
input string               InpDiasBloqueados      = "";           // Dias sem operar (AAAA.MM.DD;AAAA.MM.DD)

input group "=== Registro ==="
input bool                 InpDiario              = true;         // Gravar diario de negocios (CSV)
input ENUM_CARD_LOG        InpLog                 = CARD_LOG_INFO; // Nivel de log
input bool                 InpPainel              = true;         // Mostrar painel no grafico

//--- Estado ---------------------------------------------------------
CMercado               g_mercado;
CSessao                g_sessao;
CGestorRisco           g_risco;
CExecutor              g_exec;
CDiario                g_diario;
CExportadorOtimizacao  g_exportador;
CEstrategia           *g_estrategia = NULL;
datetime               g_ultimaBarra = 0;
double                 g_ultimoAberto = 0.0;   // P/L aberto da ultima cotacao valida
string                 g_estado = "";

//+------------------------------------------------------------------+
CEstrategia *CriarEstrategia(void)
  {
   switch(InpEstrategia)
     {
      case CARD_EST_ALEATORIA:
         return new CEstrategiaAleatoria(InpAleatProb, InpAleatSemente);
      case CARD_EST_NENHUMA:
      default:
         return new CEstrategiaNenhuma();
     }
  }

//+------------------------------------------------------------------+
bool EmTester(void) { return (bool)MQLInfoInteger(MQL_TESTER); }

//+------------------------------------------------------------------+
int OnInit(void)
  {
   CLog::Nivel(InpLog);
   CLog::Info(StringFormat("%s v%s iniciando em %s", CARDUME_NOME, CARDUME_VERSAO, _Symbol));

   //--- 1. Guarda de conta real
   ENUM_ACCOUNT_TRADE_MODE modoConta = (ENUM_ACCOUNT_TRADE_MODE)AccountInfoInteger(ACCOUNT_TRADE_MODE);
   if(modoConta == ACCOUNT_TRADE_MODE_REAL && !InpPermitirContaReal && !EmTester())
     {
      string msg = "Conta REAL detectada e 'Permitir operar em conta REAL' esta desligado. "
                   "O Cardume NAO vai iniciar. Teste em conta demo primeiro.";
      CLog::Erro(msg);
      Alert(CARDUME_NOME, ": ", msg);
      return INIT_FAILED;
     }
   if(modoConta == ACCOUNT_TRADE_MODE_REAL && !EmTester())
      CLog::Aviso("ATENCAO: operando em conta REAL.");

   //--- 2. Serie continua (WIN$, WIN$N) nao e negociavel
   if(StringFind(_Symbol, "$") >= 0 && !EmTester())
     {
      CLog::Erro("Simbolo de serie continua (" + _Symbol + ") nao e negociavel. Use o contrato vigente (ex.: WINZ26).");
      return INIT_FAILED;
     }

   //--- 3. Parametros obrigatorios
   if(InpStopPts <= 0)
     {
      CLog::Erro("Stop em pontos e obrigatorio (> 0).");
      return INIT_PARAMETERS_INCORRECT;
     }
   if(InpContratos <= 0 || InpContratos > InpMaxContratos)
     {
      CLog::Erro("Contratos por entrada deve ser > 0 e <= teto absoluto de contratos.");
      return INIT_PARAMETERS_INCORRECT;
     }
   if(InpTrailInicioPts > 0 && InpTrailDistPts <= 0)
     {
      CLog::Erro("Trailing ligado exige distancia > 0.");
      return INIT_PARAMETERS_INCORRECT;
     }

   //--- 4. Modulos
   if(!g_mercado.Init(_Symbol))
      return INIT_FAILED;
   if(g_mercado.NormalizarVolume(InpContratos) <= 0)
     {
      CLog::Erro("Quantidade de contratos invalida para este simbolo.");
      return INIT_PARAMETERS_INCORRECT;
     }
   if(!CMercado::ContaNetting())
      CLog::Aviso("Conta em modo HEDGING. A B3 opera em netting; o Cardume foi desenhado para netting.");
   int dias = g_mercado.DiasParaVencer(TimeCurrent());
   if(dias >= 0 && dias <= 3 && !EmTester())
      CLog::Aviso(StringFormat("O contrato %s vence em %d dia(s). Planeje a rolagem.", _Symbol, dias));

   if(!g_sessao.Init(InpInicio, InpUltimaEntrada, InpZeragem, InpZeragemVencimento, InpDiasBloqueados))
      return INIT_PARAMETERS_INCORRECT;
   if(!g_risco.Init(_Symbol, InpMagic, InpPerdaMaxDia, InpMetaDia, InpMaxEntradasDia, InpMaxPerdasSeguidas))
      return INIT_PARAMETERS_INCORRECT;
   if(!g_exec.Init(GetPointer(g_mercado), InpMagic, InpDesvioPts))
      return INIT_FAILED;
   g_diario.Init(_Symbol, InpMagic, InpDiario);

   g_estrategia = CriarEstrategia();
   if(g_estrategia == NULL || !g_estrategia.Init(_Symbol, InpTimeframe))
     {
      CLog::Erro("Falha ao iniciar a estrategia.");
      return INIT_FAILED;
     }
   CLog::Info("Estrategia: " + g_estrategia.Nome() + " em " + EnumToString(InpTimeframe));
   if(InpEstrategia == CARD_EST_NENHUMA)
      CLog::Info("Modo observador: nenhuma ordem sera enviada.");

   g_ultimaBarra = iTime(_Symbol, InpTimeframe, 0);
   EventSetTimer(1);
   return INIT_SUCCEEDED;
  }

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   EventKillTimer();
   if(CheckPointer(g_estrategia) == POINTER_DYNAMIC)
     {
      g_estrategia.Deinit();
      delete g_estrategia;
     }
   g_estrategia = NULL;
   Comment("");
  }

//+------------------------------------------------------------------+
bool NovaBarra(void)
  {
   datetime t = iTime(_Symbol, InpTimeframe, 0);
   if(t == 0 || t == g_ultimaBarra)
      return false;
   g_ultimaBarra = t;
   return true;
  }

//+------------------------------------------------------------------+
void TratarSinal(const ENUM_CARD_SINAL sinal, const datetime agora, const bool venceHoje)
  {
   if(sinal == CARD_SINAL_NENHUM)
      return;
   int dir = g_exec.Direcao();
   if(sinal == CARD_SINAL_ZERAR)
     {
      if(dir != 0)
         g_exec.Zerar("estrategia pediu zerar");
      return;
     }
   int desejada = (sinal == CARD_SINAL_COMPRA) ? 1 : -1;
   if(dir == desejada)
      return;
   if(dir != 0)
     {
      if(!InpInverterNoOposto)
         return;
      if(!g_exec.Zerar("sinal oposto"))
         return;
      g_risco.Atualizar(agora, 0.0);
     }
   if(!g_sessao.PodeAbrir(agora, venceHoje))
     {
      CLog::Debug("Sinal ignorado: fora da janela de entradas.");
      return;
     }
   if(!g_mercado.CotacaoValida())
     {
      CLog::Aviso(StringFormat("Sinal ignorado: cotacao suspeita (bid %g, ask %g).", g_mercado.Bid(), g_mercado.Ask()));
      return;
     }
   string motivo;
   if(!g_risco.PodeAbrir(motivo))
     {
      CLog::Info("Sinal ignorado: " + motivo);
      return;
     }
   double volume = g_mercado.NormalizarVolume(MathMin(InpContratos, InpMaxContratos));
   if(volume <= 0)
      return;
   g_exec.Abrir(desejada, volume, InpStopPts, InpAlvoPts, CARDUME_NOME + " " + g_estrategia.Nome());
  }

//+------------------------------------------------------------------+
//| Ciclo principal: a ordem dos passos e a ordem de prioridade.      |
//+------------------------------------------------------------------+
void Ciclo(void)
  {
   if(g_estrategia == NULL)
      return;
   datetime agora = TimeCurrent();
   bool venceHoje = g_mercado.VenceHoje(agora);
   bool cotacaoOk = g_mercado.CotacaoValida();
   // Com cotacao suspeita, o P/L aberto calculado pelo terminal e lixo: mantem o ultimo valido.
   double aberto = g_exec.ResultadoAberto();
   if(!g_exec.TemPosicao())
      g_ultimoAberto = 0.0;
   else
      if(cotacaoOk)
         g_ultimoAberto = aberto;
   g_risco.Atualizar(agora, g_ultimoAberto);

   // 1. Parada manual
   if(CGestorRisco::ParadaManual())
     {
      g_exec.Zerar("parada manual (" + CARDUME_GV_PARAR + ")");
      g_estado = "PARADO (manual)";
      return;
     }
   // 2. Horario de zeragem
   if(g_sessao.DeveZerar(agora, venceHoje))
     {
      g_exec.Zerar(venceHoje ? "zeragem (vencimento)" : "zeragem de fim de dia");
      g_estado = "Fora do horario";
      return;
     }
   // 3. Limites do dia
   if(g_risco.PerdaMaximaAtingida())
     {
      if(g_exec.TemPosicao())
         CLog::Aviso(StringFormat("Perda maxima do dia: %s | bid %g ask %g", g_risco.Resumo(),
                                  g_mercado.Bid(), g_mercado.Ask()));
      g_exec.Zerar("perda maxima do dia");
      g_estado = "BLOQUEADO: perda maxima do dia";
      return;
     }
   if(g_risco.MetaAtingida())
     {
      g_exec.Zerar("meta do dia");
      g_estado = "BLOQUEADO: meta do dia atingida";
      return;
     }
   // 4. Protecao da posicao aberta
   if(cotacaoOk)
      g_exec.GerenciarStops(InpBreakevenPts, InpBreakevenFolgaPts, InpTrailInicioPts, InpTrailDistPts, InpTrailPassoPts);
   // 5. Estrategia (so em barra nova)
   if(NovaBarra())
      TratarSinal(g_estrategia.Sinal(agora, g_exec.Direcao()), agora, venceHoje);
   g_estado = g_sessao.PodeAbrir(agora, venceHoje) ? "Operando" : "Aguardando janela";
  }

//+------------------------------------------------------------------+
void Painel(void)
  {
   if(!InpPainel || (EmTester() && !MQLInfoInteger(MQL_VISUAL_MODE)))
      return;
   int dir = g_exec.Direcao();
   Comment(StringFormat("%s v%s | %s | %s\n%s\nPosicao: %s %g\n%s\nParada manual: variavel global %s = 1",
                        CARDUME_NOME, CARDUME_VERSAO, g_estrategia != NULL ? g_estrategia.Nome() : "-", g_estado,
                        g_sessao.Descricao(),
                        dir > 0 ? "COMPRADO" : dir < 0 ? "VENDIDO" : "ZERADO", g_exec.Volume(),
                        g_risco.Resumo(), CARDUME_GV_PARAR));
  }

//+------------------------------------------------------------------+
void OnTick(void)
  {
   if(g_estrategia != NULL)
     {
      MqlTick tick;
      if(SymbolInfoTick(_Symbol, tick))
         g_estrategia.AoTick(tick);
     }
   Ciclo();
   Painel();
  }

void OnTimer(void)
  {
   Ciclo();
   Painel();
  }

void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &request, const MqlTradeResult &result)
  {
   g_diario.Registrar(trans);
  }

//+------------------------------------------------------------------+
//| Strategy Tester                                                   |
//+------------------------------------------------------------------+
double OnTester(void)
  {
   CardEnviarFrameDiario(_Symbol, InpMagic);
   // Criterio customizado simples: lucro liquido / (rebaixamento maximo + 1).
   double lucro = TesterStatistics(STAT_PROFIT);
   double dd = TesterStatistics(STAT_EQUITY_DD);
   return lucro / (dd + 1.0);
  }

void OnTesterInit(void)   { g_exportador.Iniciar(_Symbol); }
void OnTesterPass(void)   { g_exportador.ProcessarFrames(); }
void OnTesterDeinit(void) { g_exportador.Finalizar(); }
//+------------------------------------------------------------------+
