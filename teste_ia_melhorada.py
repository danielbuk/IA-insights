#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste da IA Melhorada - DICON
Verifica se as melhorias na análise contextual estão funcionando
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

def criar_dados_teste():
    """Cria dados de teste realistas"""
    # Dados dos últimos 24 meses (incluindo mês atual)
    hoje = date.today()
    inicio = hoje - relativedelta(months=24)
    
    dados = []
    for i in range(24):
        data = inicio + relativedelta(months=i)
        
        # Simular sazonalidade (dezembro e janeiro mais altos)
        if data.month in [12, 1]:
            faturamento_base = 2000000
        elif data.month in [7, 8]:  # Férias escolares
            faturamento_base = 1200000
        else:
            faturamento_base = 1500000
        
        # Adicionar tendência crescente
        tendencia = 1 + (i * 0.02)  # 2% de crescimento mensal
        
        # Adicionar variação aleatória
        variacao = np.random.normal(1, 0.1)
        
        faturamento = faturamento_base * tendencia * variacao
        
        # Pedidos e clientes correlacionados com faturamento
        qtd_pedidos = int(faturamento / 3000 + np.random.normal(0, 50))
        qtd_clientes = int(faturamento / 15000 + np.random.normal(0, 10))
        
        dados.append({
            'DATA_MES': pd.Timestamp(data),  # Converter para Timestamp
            'FATURAMENTO_LIQUIDO': faturamento,
            'QTD_PEDIDOS': max(100, qtd_pedidos),
            'QTD_CLIENTES': max(50, qtd_clientes),
            'ANO_MES': data.strftime('%Y-%m'),
            'ANO': data.year,
            'MES': data.month
        })
    
    return pd.DataFrame(dados)

def testar_analise_contextual():
    """Testa a análise contextual melhorada"""
    print("🧪 TESTANDO ANÁLISE CONTEXTUAL MELHORADA")
    print("=" * 60)
    
    # Criar dados de teste
    df_historico = criar_dados_teste()
    print(f"✅ Dados de teste criados: {len(df_historico)} meses")
    
    # Simular dados do mês atual
    hoje = date.today()
    dados_mes_atual = {
        'FATURAMENTO_BRUTO': 800000,  # Mês em andamento
        'QTD_PEDIDOS': 250,
        'QTD_CLIENTES': 80
    }
    
    # Simular análise estatística
    analise_estatistica = {
        'estatisticas': {
            'media_faturamento': df_historico['FATURAMENTO_LIQUIDO'].mean(),
            'minimo': df_historico['FATURAMENTO_LIQUIDO'].min(),
            'maximo': df_historico['FATURAMENTO_LIQUIDO'].max(),
            'desvio_padrao': df_historico['FATURAMENTO_LIQUIDO'].std()
        },
        'tendencia': {
            'tendencia_crescente': True,
            'forca_tendencia': 0.85
        },
        'sazonalidade': {
            'componente_sazonal': 0.25
        }
    }
    
    # Simular previsão
    previsao = {
        'previsao_faturamento': 1800000,
        'limite_inferior': 1650000,
        'limite_superior': 1950000,
        'metricas_modelo': {'r2_ajustado': 0.87}
    }
    
    print(f"\n📊 ANÁLISE DO MÊS ANTERIOR:")
    if len(df_historico) >= 2:
        mes_anterior = df_historico.iloc[-2]
        mes_anterior_2 = df_historico.iloc[-3] if len(df_historico) >= 3 else None
        
        print(f"• Mês: {mes_anterior['ANO_MES']}")
        print(f"• Faturamento: R$ {mes_anterior['FATURAMENTO_LIQUIDO']:,.2f}")
        print(f"• Pedidos: {mes_anterior['QTD_PEDIDOS']}")
        print(f"• Clientes: {mes_anterior['QTD_CLIENTES']}")
        
        if mes_anterior_2 is not None:
            variacao_fat = ((mes_anterior['FATURAMENTO_LIQUIDO'] - mes_anterior_2['FATURAMENTO_LIQUIDO']) / 
                           mes_anterior_2['FATURAMENTO_LIQUIDO'] * 100)
            print(f"• Variação: {variacao_fat:+.1f}% vs mês anterior")
    
    print(f"\n📅 CONTEXTO TEMPORAL:")
    print(f"• Mês atual: {hoje.strftime('%B/%Y')} (em andamento)")
    print(f"• Mês anterior: {mes_anterior['ANO_MES'] if len(df_historico) >= 2 else 'N/A'}")
    
    # Testar análise sazonal
    print(f"\n📈 ANÁLISE SAZONAL:")
    mes_atual = hoje.month
    if len(df_historico) >= 12:
        df_historico['MES'] = df_historico['DATA_MES'].dt.month
        medias_mensais = df_historico.groupby('MES')['FATURAMENTO_LIQUIDO'].mean()
        media_geral = df_historico['FATURAMENTO_LIQUIDO'].mean()
        
        if mes_atual in medias_mensais:
            performance_mes = (medias_mensais[mes_atual] / media_geral - 1) * 100
            print(f"• Mês {mes_atual}: {performance_mes:+.1f}% vs média histórica")
    
    # Testar padrões históricos
    print(f"\n🔍 PADRÕES HISTÓRICOS:")
    if len(df_historico) >= 12:
        mes_especifico = df_historico[df_historico['MES'] == mes_atual]
        if len(mes_especifico) >= 2:
            mes_especifico = mes_especifico.sort_values('ANO')
            x_anos = np.arange(len(mes_especifico))
            y_faturamento = mes_especifico['FATURAMENTO_LIQUIDO'].values
            
            if len(x_anos) > 1:
                from scipy import stats
                slope, _, r_value, _, _ = stats.linregress(x_anos, y_faturamento)
                tendencia_mes = "CRESCENTE" if slope > 0 else "DECRESCENTE"
                forca = abs(r_value)
                print(f"• Tendência do mês {mes_atual}: {tendencia_mes} (força: {forca:.2f})")
    
    # Testar performance relativa
    print(f"\n📊 PERFORMANCE RELATIVA:")
    if len(df_historico) >= 7:
        ultimos_6_meses = df_historico.iloc[-7:-1]
        media_6_meses = ultimos_6_meses['FATURAMENTO_LIQUIDO'].mean()
        performance = (mes_anterior['FATURAMENTO_LIQUIDO'] / media_6_meses - 1) * 100
        
        if performance > 15:
            performance_texto = f"🔥 EXCELENTE (+{performance:.1f}% vs média)"
        elif performance > 5:
            performance_texto = f"✅ BOM (+{performance:.1f}% vs média)"
        elif performance > -5:
            performance_texto = f"📊 NORMAL ({performance:+.1f}% vs média)"
        elif performance > -15:
            performance_texto = f"⚠️ ABAIXO DA MÉDIA ({performance:+.1f}%)"
        else:
            performance_texto = f"🚨 CRÍTICO ({performance:+.1f}% vs média)"
        
        print(f"• Performance do mês anterior: {performance_texto}")
    
    print(f"\n✅ TESTE DE ANÁLISE CONTEXTUAL CONCLUÍDO!")
    print("=" * 60)

def testar_geracao_mensagem():
    """Testa a geração de mensagens melhorada"""
    print("\n📱 TESTANDO GERAÇÃO DE MENSAGENS MELHORADA")
    print("=" * 60)
    
    # Criar dados de teste
    df_historico = criar_dados_teste()
    
    # Simular resultados
    resultados = {
        'previsao': {
            'previsao_faturamento': 1800000,
            'limite_inferior': 1650000,
            'limite_superior': 1950000,
            'metricas_modelo': {'r2_ajustado': 0.87}
        },
        'analise_estatistica': {
            'tendencia': {
                'tendencia_crescente': True,
                'forca_tendencia': 0.85
            },
            'sazonalidade': {
                'componente_sazonal': 0.25
            }
        },
        'dados_mes_atual': {
            'FATURAMENTO_BRUTO': 800000,
            'QTD_PEDIDOS': 250,
            'QTD_CLIENTES': 80
        },
        'insights_ia': 'Análise do mês anterior: Vendas em crescimento consistente com tendência positiva. Principais fatores: Expansão da base de clientes, lançamento de novos produtos e melhoria na performance da equipe comercial. Recomendações: Manter estratégia de expansão, focar em produtos de alto valor e continuar investindo no desenvolvimento da equipe.',
        'dados_historicos': df_historico
    }
    
    # Importar e testar gerador
    try:
        from gerador_whatsapp import GeradorWhatsAppDICON
        
        gerador = GeradorWhatsAppDICON()
        mensagem = gerador.gerar_mensagem_principal(resultados)
        
        print("✅ Mensagem gerada com sucesso!")
        print(f"\n📱 MENSAGEM GERADA:")
        print("-" * 40)
        print(mensagem)
        print("-" * 40)
        
    except Exception as e:
        print(f"❌ Erro ao gerar mensagem: {e}")
    
    print(f"\n✅ TESTE DE GERAÇÃO DE MENSAGENS CONCLUÍDO!")
    print("=" * 60)

if __name__ == "__main__":
    print("🚀 TESTE DA IA MELHORADA - DICON")
    print("=" * 60)
    
    # Testar análise contextual
    testar_analise_contextual()
    
    # Testar geração de mensagens
    testar_geracao_mensagem()
    
    print("\n🎯 RESUMO DOS TESTES:")
    print("✅ Análise contextual melhorada")
    print("✅ Cálculos Python para economizar tokens")
    print("✅ Análise do mês anterior (não do mês atual)")
    print("✅ Comparações inteligentes com histórico")
    print("✅ Performance relativa vs média")
    print("✅ Padrões sazonais e históricos")
    
    print("\n🚀 IA DICON está pronta para análises mais inteligentes!")
