//+------------------------------------------------------------------+
//| Cardume - TickClassifier.mqh                                      |
//| Classificacao do lado agressor de cada tick (base do order flow). |
//|                                                                  |
//| O que se sabe do MT5 na B3 (ver docs/pesquisa):                   |
//|  - CopyTicks traz TICK_FLAG_BUY (32) e TICK_FLAG_SELL (64) nos    |
//|    negocios: valores tipicos 56 (=8+16+32) e 88 (=8+16+64).       |
//|  - SymbolInfoTick NAO traz essas flags: use CopyTicks.            |
//|  - Ha ticks com flag 0 que trazem preco/volume (hipotese: diretos)|
//|  - Ha ticks com BUY e SELL juntos (96): direcao indefinida.       |
//|  - Simbolos customizados PERDEM as flags.                         |
//| Nada disso e documentado oficialmente e pode variar por           |
//| corretora. Por isso as regras ficam explicitas aqui e o           |
//| diagnostico (CardumeDiagFlags) mede a realidade de cada feed.     |
//| Licenca: GPL-3.0                                                  |
//+------------------------------------------------------------------+
#ifndef CARDUME_FLOW_TICKCLASSIFIER_MQH
#define CARDUME_FLOW_TICKCLASSIFIER_MQH

enum ENUM_CARD_AGRESSOR
  {
   CARD_AGR_NAO_NEGOCIO = 0,  // so mudou bid/ask (nao e negocio)
   CARD_AGR_COMPRA      = 1,  // agressao compradora
   CARD_AGR_VENDA       = 2,  // agressao vendedora
   CARD_AGR_INDEFINIDO  = 3,  // BUY e SELL juntos
   CARD_AGR_SEM_LADO    = 4   // negocio sem lado (flag 0 com volume, ou LAST sem BUY/SELL)
  };

ENUM_CARD_AGRESSOR CardClassificarTick(const MqlTick &t)
  {
   bool compra = (t.flags & TICK_FLAG_BUY) != 0;
   bool venda  = (t.flags & TICK_FLAG_SELL) != 0;
   if(compra && venda)
      return CARD_AGR_INDEFINIDO;
   if(compra)
      return CARD_AGR_COMPRA;
   if(venda)
      return CARD_AGR_VENDA;
   bool negocio = (t.flags & (TICK_FLAG_LAST | TICK_FLAG_VOLUME)) != 0;
   if(negocio || (t.flags == 0 && t.last > 0 && t.volume_real > 0))
      return CARD_AGR_SEM_LADO;
   return CARD_AGR_NAO_NEGOCIO;
  }

// Contadores de fluxo para um periodo (usado pelo diagnostico e,
// nas proximas fases, por delta/CVD).
struct SCardContagemFluxo
  {
   long              total;
   long              compra;
   long              venda;
   long              indefinido;
   long              semLado;
   long              naoNegocio;
   double            volCompra;
   double            volVenda;
   double            volIndefinido;
   double            volSemLado;
   long              histograma[128];   // contagem por valor bruto de flags (0..127)

   void              Zerar(void)
     {
      total = 0; compra = 0; venda = 0; indefinido = 0; semLado = 0; naoNegocio = 0;
      volCompra = 0; volVenda = 0; volIndefinido = 0; volSemLado = 0;
      ArrayInitialize(histograma, 0);
     }

   void              Adicionar(const MqlTick &t)
     {
      total++;
      histograma[(int)(t.flags & 127)]++;
      double v = t.volume_real > 0 ? t.volume_real : (double)t.volume;
      switch(CardClassificarTick(t))
        {
         case CARD_AGR_COMPRA:     compra++;     volCompra += v;     break;
         case CARD_AGR_VENDA:      venda++;      volVenda += v;      break;
         case CARD_AGR_INDEFINIDO: indefinido++; volIndefinido += v; break;
         case CARD_AGR_SEM_LADO:   semLado++;    volSemLado += v;    break;
         default:                  naoNegocio++;                     break;
        }
     }

   // Delta do periodo = volume comprador agressor - volume vendedor agressor.
   double            Delta(void) const { return volCompra - volVenda; }

   // "flag=contagem|flag=contagem" so dos valores que apareceram.
   string            HistogramaTexto(void) const
     {
      string s = "";
      for(int i = 0; i < 128; i++)
         if(histograma[i] > 0)
            s += (s == "" ? "" : "|") + IntegerToString(i) + "=" + IntegerToString(histograma[i]);
      return s;
     }
  };

#endif
