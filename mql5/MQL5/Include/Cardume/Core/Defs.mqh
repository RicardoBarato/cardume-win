//+------------------------------------------------------------------+
//| Cardume - robo open source para o mini indice (WIN) na B3         |
//| Licenca: GPL-3.0 - veja LICENSE na raiz do repositorio            |
//|                                                                  |
//| Defs.mqh: constantes e enumeracoes compartilhadas por todo o      |
//| projeto. Codigo em ASCII puro (sem acentos) de proposito: o       |
//| MetaEditor nao trata bem UTF-8 sem BOM.                           |
//+------------------------------------------------------------------+
#ifndef CARDUME_CORE_DEFS_MQH
#define CARDUME_CORE_DEFS_MQH

#define CARDUME_NOME      "Cardume"
#define CARDUME_VERSAO    "0.1.0"
// Pasta dentro de <pasta de dados>\MQL5\Files onde tudo e gravado.
// No tester, cada agente grava na sua propria pasta: Tester\Agent-*\MQL5\Files.
#define CARDUME_PASTA     "Cardume"
// Flag extra dos FileOpen. 0 = pasta MQL5\Files do terminal (segue o terminal,
// inclusive no modo portatil). Troque por FILE_COMMON para usar a pasta Common
// (sempre em %APPDATA%, compartilhada entre terminais e agentes do tester).
#define CARDUME_ARQ_COMUM 0
// Variavel global do terminal que funciona como botao de parada manual.
// Crie com F3 (Variaveis Globais) e valor 1 para zerar e parar o robo.
#define CARDUME_GV_PARAR  "CARDUME_PARAR"
// Spread acima disto (em ticks) = cotacao suspeita: o robo nao entra nem
// usa o P/L aberto no risco do dia. No WIN 1 tick = 5 pontos.
#define CARDUME_SPREAD_MAX_TICKS 40

// Sinal devolvido por uma estrategia.
enum ENUM_CARD_SINAL
  {
   CARD_SINAL_NENHUM = 0,   // nada a fazer
   CARD_SINAL_COMPRA = 1,   // quer estar comprado
   CARD_SINAL_VENDA  = -1,  // quer estar vendido
   CARD_SINAL_ZERAR  = 2    // quer estar fora do mercado
  };

// Estrategias disponiveis (cada uma e um plugin em Include/Cardume/Strategies).
enum ENUM_CARD_ESTRATEGIA
  {
   CARD_EST_NENHUMA   = 0,  // Nenhuma (modo observador, nao opera)
   CARD_EST_ALEATORIA = 1   // Aleatoria (benchmark / teste de infraestrutura)
  };

// Niveis de log.
enum ENUM_CARD_LOG
  {
   CARD_LOG_DEBUG = 0,      // Debug (tudo)
   CARD_LOG_INFO  = 1,      // Info
   CARD_LOG_AVISO = 2,      // Avisos
   CARD_LOG_ERRO  = 3       // Somente erros
  };

#endif
