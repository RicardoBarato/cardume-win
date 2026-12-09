//+------------------------------------------------------------------+
//| Cardume - Session.mqh                                             |
//| Maquina de horarios da sessao da B3.                              |
//|                                                                  |
//| Nenhum horario fica fixo no codigo: a B3 muda a grade (ex.: com   |
//| o horario de verao dos EUA). Confira a grade vigente em           |
//| docs/CONTRATO-WIN.md e ajuste os parametros.                      |
//|                                                                  |
//|  inicio ........ primeira entrada permitida                       |
//|  ultimaEntrada . nenhuma entrada nova a partir daqui              |
//|  zeragem ....... zera tudo a partir daqui (dia normal)            |
//|  zeragemVenc ... zera tudo a partir daqui (dia de vencimento)     |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_SESSION_SESSION_MQH
#define CARDUME_SESSION_SESSION_MQH

#include "../Core/Logger.mqh"
#include "../Core/TimeUtils.mqh"

class CSessao
  {
private:
   int               m_inicio;
   int               m_ultimaEntrada;
   int               m_zeragem;
   int               m_zeragemVenc;
   string            m_bloqueados;   // ";YYYY.MM.DD;YYYY.MM.DD;"

   int               ZeragemDoDia(const bool venceHoje) const
     {
      return venceHoje ? MathMin(m_zeragem, m_zeragemVenc) : m_zeragem;
     }

public:
                     CSessao(void) : m_inicio(-1), m_ultimaEntrada(-1), m_zeragem(-1),
                     m_zeragemVenc(-1), m_bloqueados(";") {}

   bool              Init(const string inicio, const string ultimaEntrada,
                          const string zeragem, const string zeragemVenc,
                          const string diasBloqueados)
     {
      m_inicio        = CardHHMM(inicio);
      m_ultimaEntrada = CardHHMM(ultimaEntrada);
      m_zeragem       = CardHHMM(zeragem);
      m_zeragemVenc   = CardHHMM(zeragemVenc);
      if(m_inicio < 0 || m_ultimaEntrada < 0 || m_zeragem < 0 || m_zeragemVenc < 0)
        {
         CLog::Erro("Horario invalido. Use o formato HH:MM (ex.: 09:15).");
         return false;
        }
      if(!(m_inicio < m_ultimaEntrada && m_ultimaEntrada <= m_zeragem))
        {
         CLog::Erro("Horarios fora de ordem: exige inicio < ultima entrada <= zeragem.");
         return false;
        }
      if(m_zeragemVenc <= m_inicio)
        {
         CLog::Erro("Zeragem do dia de vencimento precisa ser depois do inicio.");
         return false;
        }
      // Lista de dias sem operacao (feriados, Copom, payroll...): "2026.12.24;2026.12.31"
      string lista = diasBloqueados;
      StringReplace(lista, " ", "");
      StringReplace(lista, ",", ";");
      m_bloqueados = ";" + lista + ";";
      CLog::Info("Sessao: " + Descricao());
      return true;
     }

   bool              DiaBloqueado(const datetime agora) const
     {
      return StringFind(m_bloqueados, ";" + TimeToString(agora, TIME_DATE) + ";") >= 0;
     }

   // Pode abrir posicao nova agora?
   bool              PodeAbrir(const datetime agora, const bool venceHoje) const
     {
      if(DiaBloqueado(agora))
         return false;
      int m = CardMinutoDoDia(agora);
      int fim = MathMin(m_ultimaEntrada, ZeragemDoDia(venceHoje));
      return m >= m_inicio && m < fim;
     }

   // Precisa estar zerado agora?
   bool              DeveZerar(const datetime agora, const bool venceHoje) const
     {
      return CardMinutoDoDia(agora) >= ZeragemDoDia(venceHoje);
     }

   string            Descricao(void) const
     {
      return StringFormat("entradas %s-%s | zeragem %s (vencimento %s)",
                          CardMinutosTexto(m_inicio), CardMinutosTexto(m_ultimaEntrada),
                          CardMinutosTexto(m_zeragem), CardMinutosTexto(m_zeragemVenc));
     }
  };

#endif
