//+------------------------------------------------------------------+
//| Cardume - Logger.mqh                                              |
//| Log com niveis. Tudo sai na aba "Experts" do terminal / tester.   |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_CORE_LOGGER_MQH
#define CARDUME_CORE_LOGGER_MQH

#include "Defs.mqh"

class CLog
  {
private:
   static ENUM_CARD_LOG s_nivel;
   static void       Emitir(const string tag, const string msg)
     {
      PrintFormat("[%s][%s] %s", CARDUME_NOME, tag, msg);
     }
public:
   static void       Nivel(const ENUM_CARD_LOG nivel) { s_nivel = nivel; }
   static void       Debug(const string msg) { if(s_nivel <= CARD_LOG_DEBUG) Emitir("DEBUG", msg); }
   static void       Info(const string msg)  { if(s_nivel <= CARD_LOG_INFO)  Emitir("INFO", msg); }
   static void       Aviso(const string msg) { if(s_nivel <= CARD_LOG_AVISO) Emitir("AVISO", msg); }
   static void       Erro(const string msg)  { Emitir("ERRO", msg); }
  };

ENUM_CARD_LOG CLog::s_nivel = CARD_LOG_INFO;

#endif
