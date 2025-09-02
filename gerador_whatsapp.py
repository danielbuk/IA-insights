#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de Mensagens WhatsApp - DICON
Formata insights de IA para envio via WhatsApp com formatação adequada
"""

import re
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
import pandas as pd # Added missing import for pandas

class GeradorWhatsAppDICON:
    def __init__(self):
        """Inicializa o gerador de mensagens"""
        self.emoji_map = {
            'crescimento': '📈',
            'queda': '📉',
            'atencao': '⚠️',
            'sucesso': '✅',
            'meta': '🎯',
            'dinheiro': '💰',
            'calendario': '📅',
            'grafico': '📊',
            'lampada': '💡',
            'fogo': '🔥',
            'tendencia': '📈',
            'previsao': '🔮',
            'analise': '🔍',
            'estrategia': '🎯',
            'risco': '⚠️',
            'oportunidade': '🚀'
        }
    
    def formatar_moeda(self, valor):
        """Formata valor monetário para exibição"""
        if valor is None:
            return "R$ 0,00"
        
        try:
            valor_float = float(valor)
            return f"R$ {valor_float:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except:
            return f"R$ {valor}"
    
    def formatar_percentual(self, valor):
        """Formata percentual para exibição"""
        if valor is None:
            return "0,00%"
        
        try:
            valor_float = float(valor)
            return f"{valor_float:.2f}%".replace(".", ",")
        except:
            return f"{valor}%"
    
    def limpar_texto_ia(self, texto_ia):
        """Limpa e formata o texto da IA para WhatsApp"""
        if not texto_ia:
            return "Análise não disponível"
        
        # Remover quebras de linha excessivas
        texto = re.sub(r'\n{3,}', '\n\n', texto_ia)
        
        # Formatar listas numeradas para bullets
        texto = re.sub(r'^\d+\.\s*', '• ', texto, flags=re.MULTILINE)
        
        # Formatar títulos principais (primeira letra maiúscula)
        texto = re.sub(r'^([A-Z][^:]+):', r'*\\1:*', texto, flags=re.MULTILINE)
        
        # Formatar subtítulos (primeira letra maiúscula)
        texto = re.sub(r'^\s*([A-Z][^:]+):', r'*\\1:*', texto, flags=re.MULTILINE)
        
        # Formatar números importantes (percentuais)
        texto = re.sub(r'(\d+,\d+%)', r'*\\1*', texto)
        
        # Formatar valores monetários
        texto = re.sub(r'(R\$\s*\d+[.,]\d+)', r'*\\1*', texto)
        
        # Formatar números grandes
        texto = re.sub(r'(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)', r'*\\1*', texto)
        
        # Formatar palavras-chave importantes
        palavras_chave = ['CRESCENTE', 'DECRESCENTE', 'ALTO', 'BAIXO', 'CRÍTICO', 'OPORTUNIDADE', 'RISCO', 'META']
        for palavra in palavras_chave:
            texto = re.sub(rf'\b{palavra}\b', f'*{palavra}*', texto, flags=re.IGNORECASE)
        
        # Limpar formatação markdown que pode causar problemas
        texto = re.sub(r'\*\*([^*]+)\*\*', r'*\\1*', texto)  # **texto** -> *texto*
        texto = re.sub(r'__([^_]+)__', r'_\\1_', texto)      # __texto__ -> _texto_
        
        # Remover caracteres especiais problemáticos
        texto = re.sub(r'[\\*_`~\[\]()#+\-=|{}.!]', '', texto)
        
        return texto
    
    def gerar_mensagem_principal(self, resultados):
        """Gera mensagem principal para WhatsApp com análise contextual melhorada"""
        if not resultados:
            return "❌ Erro: Dados não disponíveis para análise"
        
        # Extrair dados principais
        previsao = resultados.get('previsao', {})
        analise = resultados.get('analise_estatistica', {})
        dados_atual = resultados.get('dados_mes_atual', {})
        insights_ia = resultados.get('insights_ia', '')
        dados_historicos = resultados.get('dados_historicos', pd.DataFrame())
        
        # Calcular progresso do mês
        hoje = date.today()
        inicio_mes = hoje.replace(day=1)
        dias_mes = (hoje - inicio_mes).days + 1
        dias_total_mes = (inicio_mes + relativedelta(months=1) - inicio_mes).days
        
        # ANÁLISE CONTEXTUAL INTELIGENTE
        contexto_mes_anterior = ""
        if len(dados_historicos) >= 2:
            mes_anterior = dados_historicos.iloc[-2]  # Último mês completo
            mes_anterior_2 = dados_historicos.iloc[-3] if len(dados_historicos) >= 3 else None
            
            # Calcular variações reais
            if mes_anterior_2 is not None:
                variacao_faturamento = ((mes_anterior['FATURAMENTO_LIQUIDO'] - mes_anterior_2['FATURAMENTO_LIQUIDO']) / 
                                      mes_anterior_2['FATURAMENTO_LIQUIDO'] * 100)
                
                variacao_pedidos = ((mes_anterior['QTD_PEDIDOS'] - mes_anterior_2['QTD_PEDIDOS']) / 
                                   mes_anterior_2['QTD_PEDIDOS'] * 100)
                
                variacao_clientes = ((mes_anterior['QTD_CLIENTES'] - mes_anterior_2['QTD_CLIENTES']) / 
                                    mes_anterior_2['QTD_CLIENTES'] * 100)
                
                # Performance vs média dos últimos 6 meses
                if len(dados_historicos) >= 7:
                    ultimos_6_meses = dados_historicos.iloc[-7:-1]
                    media_6_meses = ultimos_6_meses['FATURAMENTO_LIQUIDO'].mean()
                    performance_relativa = (mes_anterior['FATURAMENTO_LIQUIDO'] / media_6_meses - 1) * 100
                    
                    if performance_relativa > 15:
                        performance_texto = f"🔥 EXCELENTE (+{performance_relativa:.1f}% vs média)"
                    elif performance_relativa > 5:
                        performance_texto = f"✅ BOM (+{performance_relativa:.1f}% vs média)"
                    elif performance_relativa > -5:
                        performance_texto = f"📊 NORMAL ({performance_relativa:+.1f}% vs média)"
                    elif performance_relativa > -15:
                        performance_texto = f"⚠️ ABAIXO DA MÉDIA ({performance_relativa:+.1f}%)"
                    else:
                        performance_texto = f"🚨 CRÍTICO ({performance_relativa:+.1f}% vs média)"
                else:
                    performance_texto = "Dados insuficientes"
                
                contexto_mes_anterior = f"""
{self.emoji_map['calendario']} *MÊS ANTERIOR ({mes_anterior['ANO_MES']})*
• Faturamento: *{self.formatar_moeda(mes_anterior['FATURAMENTO_LIQUIDO'])}*
• Variação: *{variacao_faturamento:+.1f}%* vs mês anterior
• Pedidos: *{mes_anterior['QTD_PEDIDOS']}* ({variacao_pedidos:+.1f}%)
• Clientes: *{mes_anterior['QTD_CLIENTES']}* ({variacao_clientes:+.1f}%)
• Performance: *{performance_texto}*
"""
        
        # Mensagem principal melhorada
        mensagem = f"""*📊 RELATÓRIO PREDITIVO DICON - {hoje.strftime('%d/%m/%Y')}*

{self.emoji_map['calendario']} *MÊS ATUAL ({hoje.strftime('%B/%Y')})*
• Progresso: *{dias_mes}/{dias_total_mes} dias* ({dias_mes/dias_total_mes*100:.1f}%)
• Faturamento: *{self.formatar_moeda(dados_atual.get('FATURAMENTO_BRUTO', 0))}*
• Pedidos: *{dados_atual.get('QTD_PEDIDOS', 0)}*
• Clientes: *{dados_atual.get('QTD_CLIENTES', 0)}*

{contexto_mes_anterior}

{self.emoji_map['previsao']} *PREVISÃO PRÓXIMO MÊS*
• Faturamento: *{self.formatar_moeda(previsao.get('previsao_faturamento', 0))}*
• Confiança: *{previsao.get('metricas_modelo', {}).get('r2_ajustado', 0):.2f}*
• Intervalo: *{self.formatar_moeda(previsao.get('limite_inferior', 0))} - {self.formatar_moeda(previsao.get('limite_superior', 0))}*

{self.emoji_map['tendencia']} *ANÁLISE DE TENDÊNCIA*
• Direção: *{'↗️ CRESCENTE' if analise.get('tendencia', {}).get('tendencia_crescente', False) else '↘️ DECRESCENTE'}*
• Força: *{analise.get('tendencia', {}).get('forca_tendencia', 0):.2f}*
• Sazonalidade: *{'SIM' if analise.get('sazonalidade', {}).get('componente_sazonal', 0) > 0 else 'NÃO'}*

{self.emoji_map['analise']} *INSIGHTS ESTRATÉGICOS*
{self.limpar_texto_ia(insights_ia)[:800]}{'...' if len(insights_ia) > 800 else ''}

{self.emoji_map['atencao']} *PRÓXIMA ANÁLISE: {date.today() + timedelta(days=1):%d/%m/%Y}*
_Relatório gerado automaticamente pelo sistema de IA DICON_"""
        
        return mensagem
    
    def gerar_mensagem_resumida(self, resultados):
        """Gera mensagem resumida para WhatsApp"""
        if not resultados:
            return "❌ Dados não disponíveis"
        
        previsao = resultados.get('previsao', {})
        analise = resultados.get('analise_estatistica', {})
        
        mensagem = f"""*📊 RESUMO DICON - {date.today().strftime('%d/%m')}*

{self.emoji_map['previsao']} Próximo mês: *{self.formatar_moeda(previsao.get('previsao_faturamento', 0))}*
{self.emoji_map['tendencia']} Tendência: *{'↗️' if analise.get('tendencia', {}).get('tendencia_crescente', False) else '↘️'}*
{self.emoji_map['meta']} Confiança: *{previsao.get('metricas_modelo', {}).get('r2_ajustado', 0):.2f}*

_IA DICON - Análise preditiva automática_"""
        
        return mensagem
    
    def gerar_mensagem_alerta(self, resultados, tipo_alerta='geral'):
        """Gera mensagem de alerta baseada nos dados"""
        if not resultados:
            return "❌ Dados não disponíveis para alerta"
        
        previsao = resultados.get('previsao', {})
        analise = resultados.get('analise_estatistica', {})
        dados_atual = resultados.get('dados_mes_atual', {})
        
        if tipo_alerta == 'queda_tendencia':
            mensagem = f"""*⚠️ ALERTA DICON - TENDÊNCIA DECRESCENTE*

{self.emoji_map['atencao']} *ATENÇÃO:*
• Tendência de vendas está *DECRESCENTE*
• Força da tendência: *{analise.get('tendencia', {}).get('forca_tendencia', 0):.2f}*
• Previsão próximo mês: *{self.formatar_moeda(previsao.get('previsao_faturamento', 0))}*

{self.emoji_map['lampada']} *AÇÕES RECOMENDADAS:*
• Revisar estratégia de vendas
• Analisar produtos com baixa performance
• Verificar equipe comercial
• Implementar ações corretivas urgentes

{self.emoji_map['calendario']} *PRÓXIMA REVISÃO: {date.today() + timedelta(days=3):%d/%m}*"""
        
        elif tipo_alerta == 'meta_risco':
            # Calcular se há risco de não atingir meta
            faturamento_atual = dados_atual.get('FATURAMENTO_BRUTO', 0)
            previsao_proximo = previsao.get('previsao_faturamento', 0)
            
            # Meta estimada (média dos últimos meses + crescimento)
            media_historica = analise.get('estatisticas', {}).get('media_faturamento', 0)
            meta_estimada = media_historica * 1.05  # 5% de crescimento
            
            risco = (faturamento_atual + previsao_proximo) < meta_estimada
            
            if risco:
                mensagem = f"""*🎯 ALERTA DICON - RISCO DE META*

{self.emoji_map['atencao']} *SITUAÇÃO:*
• Meta estimada: *{self.formatar_moeda(meta_estimada)}*
• Faturamento atual: *{self.formatar_moeda(faturamento_atual)}*
• Previsão próximo mês: *{self.formatar_moeda(previsao_proximo)}*
• *RISCO DE NÃO ATINGIR META*

{self.emoji_map['lampada']} *AÇÕES URGENTES:*
• Intensificar ações comerciais
• Revisar preços e promoções
• Focar em produtos de alto valor
• Mobilizar equipe de vendas

{self.emoji_map['fogo']} *PRIORIDADE MÁXIMA*"""
            else:
                mensagem = f"""*✅ STATUS DICON - META EM DIA*

{self.emoji_map['sucesso']} *SITUAÇÃO:*
• Meta estimada: *{self.formatar_moeda(meta_estimada)}*
• Faturamento atual: *{self.formatar_moeda(faturamento_atual)}*
• Previsão próximo mês: *{self.formatar_moeda(previsao_proximo)}*
• *META EM DIA* ✅

{self.emoji_map['lampada']} *MANTER:*
• Estratégia atual está funcionando
• Continuar foco em vendas
• Monitorar indicadores diariamente

{self.emoji_map['calendario']} *PRÓXIMA REVISÃO: {date.today() + timedelta(days=7):%d/%m}*"""
        
        else:  # Alerta geral
            mensagem = f"""*📊 ALERTA DICON - MONITORAMENTO*

{self.emoji_map['atencao']} *SITUAÇÃO ATUAL:*
• Faturamento mês: *{self.formatar_moeda(dados_atual.get('FATURAMENTO_BRUTO', 0))}*
• Tendência: *{'↗️ CRESCENTE' if analise.get('tendencia', {}).get('tendencia_crescente', False) else '↘️ DECRESCENTE'}*
• Previsão: *{self.formatar_moeda(previsao.get('previsao_faturamento', 0))}*

{self.emoji_map['lampada']} *MONITORAR:*
• Evolução diária das vendas
• Performance da equipe
• Produtos com melhor resultado

{self.emoji_map['calendario']} *PRÓXIMA ANÁLISE: {date.today() + timedelta(days=1):%d/%m}*"""
        
        return mensagem
    
    def gerar_mensagem_comparativa(self, resultados, periodo_comparacao='mes_anterior'):
        """Gera mensagem comparativa com período anterior"""
        if not resultados:
            return "❌ Dados não disponíveis para comparação"
        
        dados_atual = resultados.get('dados_mes_atual', {})
        analise = resultados.get('analise_estatistica', {})
        
        if periodo_comparacao == 'mes_anterior':
            # Comparar com mês anterior (dados históricos)
            dados_historicos = resultados.get('dados_historicos', pd.DataFrame())
            
            if not dados_historicos.empty and len(dados_historicos) >= 2:
                mes_atual = dados_historicos.iloc[-1]
                mes_anterior = dados_historicos.iloc[-2]
                
                variacao_faturamento = ((mes_atual['FATURAMENTO_LIQUIDO'] - mes_anterior['FATURAMENTO_LIQUIDO']) / 
                                      mes_anterior['FATURAMENTO_LIQUIDO'] * 100) if mes_anterior['FATURAMENTO_LIQUIDO'] > 0 else 0
                
                variacao_pedidos = ((mes_atual['QTD_PEDIDOS'] - mes_anterior['QTD_PEDIDOS']) / 
                                   mes_anterior['QTD_PEDIDOS'] * 100) if mes_anterior['QTD_PEDIDOS'] > 0 else 0
                
                variacao_clientes = ((mes_atual['QTD_CLIENTES'] - mes_anterior['QTD_CLIENTES']) / 
                                    mes_anterior['QTD_CLIENTES'] * 100) if mes_anterior['QTD_CLIENTES'] > 0 else 0
                
                mensagem = f"""*📊 COMPARAÇÃO DICON - MÊS ANTERIOR*

{self.emoji_map['calendario']} *PERÍODO: {mes_atual['ANO_MES']} vs {mes_anterior['ANO_MES']}*

{self.emoji_map['dinheiro']} *FATURAMENTO:*
• Mês atual: *{self.formatar_moeda(mes_atual['FATURAMENTO_LIQUIDO'])}*
• Mês anterior: *{self.formatar_moeda(mes_anterior['FATURAMENTO_LIQUIDO'])}*
• Variação: *{self.formatar_percentual(variacao_faturamento)}* {'↗️' if variacao_faturamento > 0 else '↘️'}

{self.emoji_map['grafico']} *INDICADORES:*
• Pedidos: *{variacao_pedidos:+.1f}%* {'↗️' if variacao_pedidos > 0 else '↘️'}
• Clientes: *{variacao_clientes:+.1f}%* {'↗️' if variacao_clientes > 0 else '↘️'}

{self.emoji_map['lampada']} *ANÁLISE:*
• {'Crescimento consistente' if variacao_faturamento > 0 else 'Atenção necessária'}
• {'Manter estratégia' if variacao_faturamento > 5 else 'Revisar ações comerciais'}

{self.emoji_map['calendario']} *PRÓXIMA COMPARAÇÃO: {date.today() + timedelta(days=1):%d/%m}*"""
            else:
                mensagem = "❌ Dados insuficientes para comparação mensal"
        
        return mensagem
    
    def gerar_todas_mensagens(self, resultados):
        """Gera todas as mensagens disponíveis"""
        return {
            'principal': self.gerar_mensagem_principal(resultados),
            'resumida': self.gerar_mensagem_resumida(resultados),
            'alerta_geral': self.gerar_mensagem_alerta(resultados, 'geral'),
            'alerta_queda': self.gerar_mensagem_alerta(resultados, 'queda_tendencia'),
            'alerta_meta': self.gerar_mensagem_alerta(resultados, 'meta_risco'),
            'comparativa': self.gerar_mensagem_comparativa(resultados, 'mes_anterior')
        }

if __name__ == "__main__":
    # Teste do gerador
    gerador = GeradorWhatsAppDICON()
    
    # Dados de exemplo para teste
    dados_teste = {
        'previsao': {
            'previsao_faturamento': 1500000.00,
            'limite_inferior': 1400000.00,
            'limite_superior': 1600000.00,
            'metricas_modelo': {'r2_ajustado': 0.85}
        },
        'analise_estatistica': {
            'tendencia': {
                'tendencia_crescente': True,
                'forca_tendencia': 0.78
            },
            'sazonalidade': {'componente_sazonal': 0.15}
        },
        'dados_mes_atual': {
            'FATURAMENTO_BRUTO': 1200000.00,
            'QTD_PEDIDOS': 450,
            'QTD_CLIENTES': 120
        },
        'insights_ia': 'Análise da situação atual: Vendas em crescimento consistente. Principais fatores: Expansão da base de clientes e lançamento de novos produtos. Recomendações: Manter estratégia de expansão e focar em produtos de alto valor.',
        'dados_historicos': pd.DataFrame({
            'FATURAMENTO_LIQUIDO': [1000000.00, 1100000.00, 1200000.00, 1300000.00, 1400000.00, 1500000.00, 1600000.00],
            'QTD_PEDIDOS': [300, 350, 400, 450, 500, 550, 600],
            'QTD_CLIENTES': [100, 110, 120, 130, 140, 150, 160],
            'ANO_MES': ['2023-01', '2023-02', '2023-03', '2023-04', '2023-05', '2023-06', '2023-07']
        })
    }
    
    print("🧪 TESTE DO GERADOR DE MENSAGENS WHATSAPP")
    print("=" * 60)
    
    mensagens = gerador.gerar_todas_mensagens(dados_teste)
    
    for tipo, mensagem in mensagens.items():
        print(f"\n📱 {tipo.upper()}:")
        print("-" * 40)
        print(mensagem)
        print("-" * 40)
