//+------------------------------------------------------------------+
//| Cardume - TimeUtils.mqh                                           |
//| Funcoes de tempo. Todo horario do Cardume e o horario do SERVIDOR |
//| (TimeCurrent), que nas corretoras brasileiras e o horario da B3.  |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_CORE_TIMEUTILS_MQH
#define CARDUME_CORE_TIMEUTILS_MQH

// Converte "HH:MM" em minutos desde 00:00. Retorna -1 se invalido.
int CardHHMM(const string texto)
  {
   string partes[];
   string limpo = texto;
   StringTrimLeft(limpo);
   StringTrimRight(limpo);
   if(StringSplit(limpo, StringGetCharacter(":", 0), partes) != 2)
      return -1;
   int h = (int)StringToInteger(partes[0]);
   int m = (int)StringToInteger(partes[1]);
   if(h < 0 || h > 23 || m < 0 || m > 59)
      return -1;
   return h * 60 + m;
  }

// Minutos desde 00:00 do instante informado.
int CardMinutoDoDia(const datetime t)
  {
   MqlDateTime d;
   TimeToStruct(t, d);
   return d.hour * 60 + d.min;
  }

// 00:00:00 do dia do instante informado.
datetime CardInicioDoDia(const datetime t)
  {
   MqlDateTime d;
   TimeToStruct(t, d);
   d.hour = 0;
   d.min  = 0;
   d.sec  = 0;
   return StructToTime(d);
  }

// "YYYYMMDD" - usado em nomes de arquivo.
string CardDataArquivo(const datetime t)
  {
   MqlDateTime d;
   TimeToStruct(t, d);
   return StringFormat("%04d%02d%02d", d.year, d.mon, d.day);
  }

// Minutos -> "HH:MM".
string CardMinutosTexto(const int minutos)
  {
   return StringFormat("%02d:%02d", minutos / 60, minutos % 60);
  }

#endif
