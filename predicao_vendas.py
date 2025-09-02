#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Predição de Vendas com IA - DICON
Análise estatística avançada e machine learning para prever faturamento
"""

import pandas as pd
import numpy as np
import oracledb
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
import warnings
warnings.filterwarnings('ignore')

# Machine Learning
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

# Análise estatística
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import adfuller

# IA - Gemini (biblioteca oficial)
import google.generativeai as genai
import os

class PredicaoVendasDICON:
    def __init__(self):
        """Inicializa o sistema de predição"""
        self.db_config = {
            'host': '10.0.0.10',
            'port': 1521,
            'service': 'WINT',
            'user': 'dicon',
            'password': 'wdicon01'
        }
        
        # Configurar Gemini (biblioteca oficial)
        try:
            # Carrega a chave da API da variável de ambiente
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("A variável de ambiente GEMINI_API_KEY não foi encontrada.")
            
            genai.configure(api_key=api_key)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
            self.ia_disponivel = True
            print("✅ Gemini configurado com sucesso! (biblioteca oficial)")
        except Exception as e:
            self.ia_disponivel = False
            print(f"⚠️ Gemini não disponível - usando apenas análise estatística: {e}")
        
        # Inicializar Oracle
        try:
            oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")
        except:
            print("⚠️ Oracle Client não configurado")
    
    def conectar_oracle(self):
        """Conecta ao banco Oracle"""
        try:
            dsn = f"{self.db_config['host']}:{self.db_config['port']}/{self.db_config['service']}"
            conn = oracledb.connect(
                user=self.db_config['user'],
                password=self.db_config['password'],
                dsn=dsn
            )
            return conn
        except Exception as e:
            print(f"❌ Erro ao conectar Oracle: {e}")
            return None
    
    def obter_dados_historicos(self, meses_atras=24):
        """Obtém dados históricos de vendas para análise temporal"""
        conn = self.conectar_oracle()
        if not conn:
            return None
        
        try:
            # Calcular datas
            hoje = date.today()
            data_inicio = hoje - relativedelta(months=meses_atras)
            
            # Query para dados históricos mensais
            sql = f"""
            WITH VENDAS_MENSAL AS (
                SELECT
                    TRUNC(C.DATA, 'MM') AS DATA_MES,
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                               ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                    ELSE 0 END) AS FATURAMENTO_BRUTO,
                    COUNT(DISTINCT C.NUMPED) AS QTD_PEDIDOS,
                    COUNT(DISTINCT C.CODCLI) AS QTD_CLIENTES,
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                        DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, I.QT) 
                    ELSE 0 END) AS QTD_VENDIDA
                FROM PCPEDC C 
                JOIN PCPEDI I ON C.NUMPED = I.NUMPED
                WHERE C.DATA BETWEEN TO_DATE('{data_inicio.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') 
                                  AND TO_DATE('{hoje.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
                  AND C.CODFILIAL IN ('1', '98') 
                  AND C.POSICAO = 'F' 
                  AND C.DTCANCEL IS NULL 
                  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
                GROUP BY TRUNC(C.DATA, 'MM')
            ),
            DEVOLUCOES_MENSAL AS (
                SELECT
                    TRUNC(D.DTENT, 'MM') AS DATA_MES,
                    SUM(NVL(D.VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO
                FROM VIEW_DEVOL_RESUMO_FATURAMENTO D
                WHERE D.DTENT BETWEEN TO_DATE('{data_inicio.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') 
                                   AND TO_DATE('{hoje.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
                GROUP BY TRUNC(D.DTENT, 'MM')
            )
            SELECT 
                V.DATA_MES,
                (NVL(V.FATURAMENTO_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_LIQUIDO,
                V.QTD_PEDIDOS,
                V.QTD_CLIENTES,
                V.QTD_VENDIDA,
                EXTRACT(YEAR FROM V.DATA_MES) AS ANO,
                EXTRACT(MONTH FROM V.DATA_MES) AS MES,
                TO_CHAR(V.DATA_MES, 'YYYY-MM') AS ANO_MES
            FROM VENDAS_MENSAL V
            LEFT JOIN DEVOLUCOES_MENSAL D ON V.DATA_MES = D.DATA_MES
            ORDER BY V.DATA_MES
            """
            
            df = pd.read_sql(sql, conn)
            conn.close()
            
            if not df.empty:
                # Converter DATA_MES para datetime
                df['DATA_MES'] = pd.to_datetime(df['DATA_MES'])
                df['MES_ANO'] = df['DATA_MES'].dt.to_period('M')
                
                # Adicionar features temporais
                df['DIA_SEMANA'] = df['DATA_MES'].dt.dayofweek
                df['TRIMESTRE'] = df['DATA_MES'].dt.quarter
                df['SEMESTRE'] = df['DATA_MES'].dt.quarter.apply(lambda x: 1 if x <= 2 else 2)
                df['FERIADO'] = df['MES'].isin([12, 1, 2, 7])  # Dez, Jan, Fev, Jul
                
                return df
            else:
                return None
                
        except Exception as e:
            print(f"❌ Erro ao obter dados históricos: {e}")
            conn.close()
            return None
    
    def obter_dados_mes_atual(self):
        """Obtém dados do mês atual para comparação"""
        conn = self.conectar_oracle()
        if not conn:
            return None
        
        try:
            hoje = date.today()
            inicio_mes = hoje.replace(day=1)
            
            sql = f"""
            SELECT
                SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN 
                    DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, 
                           ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) 
                ELSE 0 END) AS FATURAMENTO_BRUTO,
                COUNT(DISTINCT C.NUMPED) AS QTD_PEDIDOS,
                COUNT(DISTINCT C.CODCLI) AS QTD_CLIENTES
            FROM PCPEDC C 
            JOIN PCPEDI I ON C.NUMPED = I.NUMPED
            WHERE C.DATA BETWEEN TO_DATE('{inicio_mes.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') 
                              AND TO_DATE('{hoje.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
              AND C.CODFILIAL IN ('1', '98') 
              AND C.POSICAO = 'F' 
              AND C.DTCANCEL IS NULL 
              AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
            """
            
            df = pd.read_sql(sql, conn)
            conn.close()
            
            return df.iloc[0] if not df.empty else None
            
        except Exception as e:
            print(f"❌ Erro ao obter dados do mês atual: {e}")
            conn.close()
            return None
    
    def analise_estatistica_avancada(self, df):
        """Realiza análise estatística avançada dos dados"""
        if df is None or df.empty:
            return {}
        
        resultados = {}
        
        # 1. Estatísticas descritivas
        resultados['estatisticas'] = {
            'media_faturamento': df['FATURAMENTO_LIQUIDO'].mean(),
            'mediana_faturamento': df['FATURAMENTO_LIQUIDO'].median(),
            'desvio_padrao': df['FATURAMENTO_LIQUIDO'].std(),
            'coeficiente_variacao': df['FATURAMENTO_LIQUIDO'].std() / df['FATURAMENTO_LIQUIDO'].mean(),
            'minimo': df['FATURAMENTO_LIQUIDO'].min(),
            'maximo': df['FATURAMENTO_LIQUIDO'].max()
        }
        
        # 2. Análise de tendência
        x_tempo = np.arange(len(df))
        y_faturamento = df['FATURAMENTO_LIQUIDO'].values
        
        # Regressão linear para tendência
        slope, intercept, r_value, p_value, std_err = stats.linregress(x_tempo, y_faturamento)
        resultados['tendencia'] = {
            'inclinacao': slope,
            'intercepto': intercept,
            'r_quadrado': r_value**2,
            'p_valor': p_value,
            'tendencia_crescente': slope > 0,
            'forca_tendencia': abs(r_value)
        }
        
        # 3. Análise de sazonalidade
        try:
            # Decomposição temporal
            df_temp = df.set_index('DATA_MES')['FATURAMENTO_LIQUIDO']
            decomposicao = seasonal_decompose(df_temp, period=12, extrapolate_trend='freq')
            
            resultados['sazonalidade'] = {
                'componente_sazonal': decomposicao.seasonal.std(),
                'componente_tendencia': decomposicao.trend.std(),
                'componente_residual': decomposicao.resid.std()
            }
        except:
            resultados['sazonalidade'] = {'erro': 'Não foi possível analisar sazonalidade'}
        
        # 4. Análise de correlação
        correlacoes = {}
        for col in ['QTD_PEDIDOS', 'QTD_CLIENTES', 'QTD_VENDIDA']:
            if col in df.columns:
                corr = df['FATURAMENTO_LIQUIDO'].corr(df[col])
                correlacoes[col] = corr
        
        resultados['correlacoes'] = correlacoes
        
        # 5. Análise de outliers
        q1 = df['FATURAMENTO_LIQUIDO'].quantile(0.25)
        q3 = df['FATURAMENTO_LIQUIDO'].quantile(0.75)
        iqr = q3 - q1
        limite_inferior = q1 - 1.5 * iqr
        limite_superior = q3 + 1.5 * iqr
        
        outliers = df[(df['FATURAMENTO_LIQUIDO'] < limite_inferior) | 
                      (df['FATURAMENTO_LIQUIDO'] > limite_superior)]
        
        resultados['outliers'] = {
            'quantidade': len(outliers),
            'percentual': len(outliers) / len(df) * 100,
            'valores': outliers['FATURAMENTO_LIQUIDO'].tolist() if not outliers.empty else []
        }
        
        return resultados
    
    def treinar_modelos_ml(self, df):
        """Treina múltiplos modelos de machine learning"""
        if df is None or len(df) < 12:  # Mínimo de 12 meses para treinar
            return {}
        
        # Preparar dados
        X = df[['MES', 'TRIMESTRE', 'SEMESTRE', 'FERIADO']].copy()
        X['MES_2'] = X['MES'] ** 2  # Feature polinomial
        X['TRIMESTRE_2'] = X['TRIMESTRE'] ** 2
        
        # Adicionar features de lag (valores anteriores)
        for lag in [1, 2, 3]:
            X[f'FATURAMENTO_LAG_{lag}'] = df['FATURAMENTO_LIQUIDO'].shift(lag)
        
        # Remover linhas com NaN
        X = X.dropna()
        y = df['FATURAMENTO_LIQUIDO'].iloc[len(df) - len(X):]
        
        if len(X) < 6:  # Mínimo para treinar
            return {}
        
        # Normalizar dados
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Modelos para testar
        modelos = {
            'Regressao_Linear': LinearRegression(),
            'Ridge': Ridge(alpha=1.0),
            'Lasso': Lasso(alpha=0.1),
            'Random_Forest': RandomForestRegressor(n_estimators=100, random_state=42),
            'Gradient_Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42)
        }
        
        resultados_modelos = {}
        
        for nome, modelo in modelos.items():
            try:
                # Validação cruzada
                scores = cross_val_score(modelo, X_scaled, y, cv=min(3, len(X)//2), scoring='r2')
                
                # Treinar modelo final
                modelo.fit(X_scaled, y)
                
                # Predições
                y_pred = modelo.predict(X_scaled)
                
                # Métricas
                mae = mean_absolute_error(y, y_pred)
                mse = mean_squared_error(y, y_pred)
                rmse = np.sqrt(mse)
                r2 = r2_score(y, y_pred)
                
                resultados_modelos[nome] = {
                    'modelo': modelo,
                    'scaler': scaler,
                    'features': X.columns.tolist(),
                    'cv_score_medio': scores.mean(),
                    'cv_score_std': scores.std(),
                    'mae': mae,
                    'rmse': rmse,
                    'r2': r2,
                    'r2_ajustado': 1 - (1-r2)*(len(X)-1)/(len(X)-len(X.columns)-1)
                }
                
            except Exception as e:
                print(f"❌ Erro ao treinar {nome}: {e}")
                continue
        
        return resultados_modelos
    
    def prever_proximo_mes(self, modelos_treinados, df_historico):
        """Faz previsão para o próximo mês"""
        if not modelos_treinados:
            return {}
        
        # Encontrar o melhor modelo baseado no R² ajustado
        melhor_modelo_nome = max(modelos_treinados.keys(), 
                                key=lambda x: modelos_treinados[x]['r2_ajustado'])
        
        melhor_modelo = modelos_treinados[melhor_modelo_nome]
        
        # Preparar dados para previsão
        ultimo_mes = df_historico['MES'].iloc[-1]
        proximo_mes = 12 if ultimo_mes == 12 else ultimo_mes + 1
        proximo_ano = df_historico['ANO'].iloc[-1] + (1 if proximo_mes == 1 else 0)
        
        # Features para previsão
        features_proximas = pd.DataFrame({
            'MES': [proximo_mes],
            'TRIMESTRE': [(proximo_mes - 1) // 3 + 1],
            'SEMESTRE': [1 if proximo_mes <= 6 else 2],
            'FERIADO': [proximo_mes in [12, 1, 2, 7]],
            'MES_2': [proximo_mes ** 2],
            'TRIMESTRE_2': [((proximo_mes - 1) // 3 + 1) ** 2]
        })
        
        # Adicionar lags
        for lag in [1, 2, 3]:
            if f'FATURAMENTO_LAG_{lag}' in melhor_modelo['features']:
                if len(df_historico) >= lag:
                    features_proximas[f'FATURAMENTO_LAG_{lag}'] = [df_historico['FATURAMENTO_LIQUIDO'].iloc[-lag]]
                else:
                    features_proximas[f'FATURAMENTO_LAG_{lag}'] = [df_historico['FATURAMENTO_LIQUIDO'].mean()]
        
        # Fazer previsão
        features_scaled = melhor_modelo['scaler'].transform(features_proximas)
        previsao = melhor_modelo['modelo'].predict(features_scaled)[0]
        
        # Calcular intervalo de confiança (simplificado)
        rmse = melhor_modelo['rmse']
        intervalo_confianca = 1.96 * rmse  # 95% de confiança
        
        return {
            'modelo_utilizado': melhor_modelo_nome,
            'proximo_mes': proximo_mes,
            'proximo_ano': proximo_ano,
            'previsao_faturamento': previsao,
            'limite_inferior': max(0, previsao - intervalo_confianca),
            'limite_superior': previsao + intervalo_confianca,
            'confianca': 0.95,
            'metricas_modelo': {
                'r2': melhor_modelo['r2'],
                'r2_ajustado': melhor_modelo['r2_ajustado'],
                'rmse': melhor_modelo['rmse']
            }
        }
    
    def gerar_insights_ia(self, df_historico, analise_estatistica, previsao, dados_mes_atual):
        """Gera insights estratégicos usando IA (Gemini) com análise contextual melhorada"""
        if not self.ia_disponivel:
            return "IA não disponível - usando apenas análise estatística"
        
        try:
            # ANÁLISE CONTEXTUAL INTELIGENTE - Cálculos Python para economizar tokens
            hoje = date.today()
            mes_atual = hoje.month
            ano_atual = hoje.year
            
            # Obter dados do mês anterior para análise real
            if len(df_historico) >= 2:
                mes_anterior = df_historico.iloc[-2]  # Último mês completo
                mes_anterior_2 = df_historico.iloc[-3] if len(df_historico) >= 3 else None
                
                # Calcular variações reais
                variacao_faturamento = ((mes_anterior['FATURAMENTO_LIQUIDO'] - mes_anterior_2['FATURAMENTO_LIQUIDO']) / 
                                      mes_anterior_2['FATURAMENTO_LIQUIDO'] * 100) if mes_anterior_2 else 0
                
                variacao_pedidos = ((mes_anterior['QTD_PEDIDOS'] - mes_anterior_2['QTD_PEDIDOS']) / 
                                   mes_anterior_2['QTD_PEDIDOS'] * 100) if mes_anterior_2 else 0
                
                variacao_clientes = ((mes_anterior['QTD_CLIENTES'] - mes_anterior_2['QTD_CLIENTES']) / 
                                    mes_anterior_2['QTD_CLIENTES'] * 100) if mes_anterior_2 else 0
                
                # Análise de sazonalidade inteligente
                sazonalidade_mes = self.analisar_sazonalidade_mes(mes_atual, df_historico)
                
                # Identificar padrões históricos
                padroes_historicos = self.identificar_padroes_historicos(df_historico, mes_atual)
                
                # Calcular performance relativa
                performance_relativa = self.calcular_performance_relativa(mes_anterior, df_historico)
                
            else:
                variacao_faturamento = variacao_pedidos = variacao_clientes = 0
                sazonalidade_mes = "Dados insuficientes"
                padroes_historicos = "Dados insuficientes"
                performance_relativa = "Dados insuficientes"
            
            # Preparar contexto para a IA com análise contextual pré-processada
            contexto = f"""
            Analise estes dados REAIS de vendas da empresa DICON e forneça insights estratégicos CONCRETOS:

            📊 ANÁLISE CONTEXTUAL DO MÊS ANTERIOR ({mes_anterior['ANO_MES'] if len(df_historico) >= 2 else 'N/A'}):
            - Faturamento: R$ {mes_anterior['FATURAMENTO_LIQUIDO']:,.2f} (variação: {variacao_faturamento:+.1f}%)
            - Pedidos: {mes_anterior['QTD_PEDIDOS']} (variação: {variacao_pedidos:+.1f}%)
            - Clientes: {mes_anterior['QTD_CLIENTES']} (variação: {variacao_clientes:+.1f}%)
            - Performance relativa: {performance_relativa}

            📅 CONTEXTO TEMPORAL:
            - Mês atual: {hoje.strftime('%B/%Y')} (em andamento)
            - Mês anterior analisado: {mes_anterior['ANO_MES'] if len(df_historico) >= 2 else 'N/A'}
            - Sazonalidade esperada: {sazonalidade_mes}
            - Padrões históricos: {padroes_historicos}

            📈 DADOS HISTÓRICOS (últimos {len(df_historico)} meses):
            - Faturamento médio: R$ {analise_estatistica['estatisticas']['media_faturamento']:,.2f}
            - Tendência: {'CRESCENTE' if analise_estatistica['tendencia']['tendencia_crescente'] else 'DECRESCENTE'}
            - Força da tendência: {analise_estatistica['tendencia']['forca_tendencia']:.2f}
            - Sazonalidade: {'SIM' if analise_estatistica['sazonalidade'].get('componente_sazonal', 0) > 0 else 'NÃO'}

            🔮 PREVISÃO PRÓXIMO MÊS:
            - Faturamento previsto: R$ {previsao['previsao_faturamento']:,.2f}
            - Confiança: {previsao['metricas_modelo']['r2_ajustado']:.2f}

            🎯 COM BASE NESTA ANÁLISE CONTEXTUAL, forneça:

            1. ANÁLISE CONCRETA do mês anterior ({mes_anterior['ANO_MES'] if len(df_historico) >= 2 else 'N/A'})
            2. COMPARAÇÃO com meses anteriores (use as variações calculadas)
            3. CONTEXTO SAZONAL (baseado no mês e padrões históricos)
            4. RECOMENDAÇÕES para o mês atual ({hoje.strftime('%B/%Y')})
            5. PROJEÇÃO realista para o mês atual
            6. AÇÕES PRIORITÁRIAS baseadas na análise

            IMPORTANTE: 
            - O mês atual ({hoje.strftime('%B/%Y')}) está em andamento
            - Foque na análise do mês anterior completo
            - Use os números reais e variações calculadas
            - Seja específico e acionável
            """
            
            # Gerar insights com Gemini (biblioteca oficial)
            try:
                response = self.gemini_model.generate_content(contexto)
                return response.text
            except Exception as e:
                return f"Erro ao gerar insights com IA: {e}"
            
        except Exception as e:
            return f"Erro ao gerar insights com IA: {e}"
    
    def analisar_sazonalidade_mes(self, mes, df_historico):
        """Analisa sazonalidade específica do mês atual"""
        if len(df_historico) < 12:
            return "Dados insuficientes para análise sazonal"
        
        try:
            # Agrupar por mês e calcular médias
            df_historico['MES'] = df_historico['DATA_MES'].dt.month
            medias_mensais = df_historico.groupby('MES')['FATURAMENTO_LIQUIDO'].mean()
            
            # Calcular média geral
            media_geral = df_historico['FATURAMENTO_LIQUIDO'].mean()
            
            # Performance do mês atual vs média
            if mes in medias_mensais:
                performance_mes = (medias_mensais[mes] / media_geral - 1) * 100
                
                if performance_mes > 10:
                    return f"ALTO - {performance_mes:+.1f}% acima da média"
                elif performance_mes < -10:
                    return f"BAIXO - {performance_mes:+.1f}% abaixo da média"
                else:
                    return f"NORMAL - {performance_mes:+.1f}% da média"
            else:
                return "Mês sem dados históricos suficientes"
                
        except Exception as e:
            return f"Erro na análise sazonal: {e}"
    
    def identificar_padroes_historicos(self, df_historico, mes_atual):
        """Identifica padrões históricos para o mês atual"""
        if len(df_historico) < 12:
            return "Dados insuficientes para padrões"
        
        try:
            # Filtrar dados do mesmo mês em anos anteriores
            df_historico['MES'] = df_historico['DATA_MES'].dt.month
            df_historico['ANO'] = df_historico['DATA_MES'].dt.year
            
            mes_especifico = df_historico[df_historico['MES'] == mes_atual]
            
            if len(mes_especifico) < 2:
                return "Poucos dados históricos para este mês"
            
            # Calcular tendência do mês específico
            mes_especifico = mes_especifico.sort_values('ANO')
            x_anos = np.arange(len(mes_especifico))
            y_faturamento = mes_especifico['FATURAMENTO_LIQUIDO'].values
            
            if len(x_anos) > 1:
                slope, _, r_value, _, _ = stats.linregress(x_anos, y_faturamento)
                tendencia_mes = "CRESCENTE" if slope > 0 else "DECRESCENTE"
                forca = abs(r_value)
                
                return f"{tendencia_mes} (força: {forca:.2f})"
            else:
                return "Tendência não calculável"
                
        except Exception as e:
            return f"Erro na análise de padrões: {e}"
    
    def calcular_performance_relativa(self, mes_anterior, df_historico):
        """Calcula performance relativa do mês anterior"""
        if len(df_historico) < 3:
            return "Dados insuficientes"
        
        try:
            # Calcular média dos últimos 6 meses (excluindo o mês anterior)
            ultimos_6_meses = df_historico.iloc[-7:-1]  # Excluir o último (mês atual) e o anterior
            media_6_meses = ultimos_6_meses['FATURAMENTO_LIQUIDO'].mean()
            
            # Performance vs média dos últimos 6 meses
            performance = (mes_anterior['FATURAMENTO_LIQUIDO'] / media_6_meses - 1) * 100
            
            if performance > 15:
                return f"EXCELENTE (+{performance:.1f}% vs média)"
            elif performance > 5:
                return f"BOM (+{performance:.1f}% vs média)"
            elif performance > -5:
                return f"NORMAL ({performance:+.1f}% vs média)"
            elif performance > -15:
                return f"ABAIXO DA MÉDIA ({performance:+.1f}%)"
            else:
                return f"CRÍTICO ({performance:+.1f}% vs média)"
                
        except Exception as e:
            return f"Erro no cálculo: {e}"
    
    def executar_analise_completa(self):
        """Executa análise completa de predição de vendas"""
        print("🚀 Iniciando análise preditiva de vendas DICON...")
        
        # 1. Obter dados históricos
        print("📊 Obtendo dados históricos...")
        df_historico = self.obter_dados_historicos(meses_atras=24)
        
        if df_historico is None or df_historico.empty:
            print("❌ Não foi possível obter dados históricos")
            return None
        
        print(f"✅ Dados obtidos: {len(df_historico)} meses")
        
        # 2. Análise estatística
        print("📈 Realizando análise estatística...")
        analise_estatistica = self.analise_estatistica_avancada(df_historico)
        
        # 3. Treinar modelos ML
        print("🤖 Treinando modelos de machine learning...")
        modelos_treinados = self.treinar_modelos_ml(df_historico)
        
        if modelos_treinados:
            print(f"✅ {len(modelos_treinados)} modelos treinados")
        else:
            print("⚠️ Não foi possível treinar modelos ML")
        
        # 4. Fazer previsão
        previsao = {}
        if modelos_treinados:
            print("🔮 Fazendo previsão para próximo mês...")
            previsao = self.prever_proximo_mes(modelos_treinados, df_historico)
        
        # 5. Dados do mês atual
        print("📅 Obtendo dados do mês atual...")
        dados_mes_atual = self.obter_dados_mes_atual()
        
        # 6. Gerar insights com IA
        print("🧠 Gerando insights estratégicos...")
        insights_ia = self.gerar_insights_ia(df_historico, analise_estatistica, previsao, dados_mes_atual)
        
        # 7. Compilar resultados
        resultados = {
            'dados_historicos': df_historico,
            'analise_estatistica': analise_estatistica,
            'modelos_treinados': modelos_treinados,
            'previsao': previsao,
            'dados_mes_atual': dados_mes_atual,
            'insights_ia': insights_ia,
            'timestamp_analise': datetime.now()
        }
        
        print("✅ Análise completa finalizada!")
        return resultados

if __name__ == "__main__":
    # Testar o sistema
    preditor = PredicaoVendasDICON()
    resultados = preditor.executar_analise_completa()
    
    if resultados:
        print("\n" + "="*60)
        print("📊 RESULTADOS DA ANÁLISE PREDITIVA")
        print("="*60)
        
        if resultados['previsao']:
            print(f"🔮 PREVISÃO PRÓXIMO MÊS: R$ {resultados['previsao']['previsao_faturamento']:,.2f}")
            print(f"📊 CONFIANÇA: {resultados['previsao']['metricas_modelo']['r2_ajustado']:.2f}")
        
        print(f"📈 TENDÊNCIA: {'↗️ CRESCENTE' if resultados['analise_estatistica']['tendencia']['tendencia_crescente'] else '↘️ DECRESCENTE'}")
        print(f"📅 DADOS ANALISADOS: {len(resultados['dados_historicos'])} meses")
        
        print("\n🧠 INSIGHTS DA IA:")
        print("-" * 40)
        print(resultados['insights_ia'][:500] + "..." if len(resultados['insights_ia']) > 500 else resultados['insights_ia'])
