#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema Completo DICON - IA + Predição + WhatsApp
Integra análise preditiva, insights de IA e geração de mensagens para WhatsApp
"""

import os
import sys
import json
from datetime import datetime, date
from pathlib import Path

# Adicionar pasta atual ao path para imports
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

try:
    from predicao_vendas import PredicaoVendasDICON
    from gerador_whatsapp import GeradorWhatsAppDICON
except ImportError as e:
    print(f"❌ Erro ao importar módulos: {e}")
    print("📁 Verifique se todos os arquivos estão na pasta IA-AUTO")
    sys.exit(1)

class SistemaCompletoDICON:
    def __init__(self):
        """Inicializa o sistema completo"""
        self.preditor = PredicaoVendasDICON()
        self.gerador_whatsapp = GeradorWhatsAppDICON()
        self.resultados = None
        self.mensagens = None
        
        # Configurações
        self.config = {
            'salvar_resultados': True,
            'gerar_todas_mensagens': True,
            'mostrar_detalhes_tecnicos': False,
            'formato_saida': 'whatsapp'  # 'whatsapp', 'console', 'ambos'
        }
    
    def executar_analise_completa(self):
        """Executa análise completa e gera mensagens"""
        print("🚀 SISTEMA COMPLETO DICON - INICIANDO ANÁLISE")
        print("=" * 60)
        
        try:
            # 1. Executar análise preditiva
            print("📊 Executando análise preditiva...")
            self.resultados = self.preditor.executar_analise_completa()
            
            if not self.resultados:
                print("❌ Falha na análise preditiva")
                return False
            
            print("✅ Análise preditiva concluída!")
            
            # 2. Gerar mensagens WhatsApp
            print("📱 Gerando mensagens para WhatsApp...")
            self.mensagens = self.gerador_whatsapp.gerar_todas_mensagens(self.resultados)
            
            if not self.mensagens:
                print("❌ Falha na geração de mensagens")
                return False
            
            print("✅ Mensagens geradas com sucesso!")
            
            # 3. Salvar resultados (opcional)
            if self.config['salvar_resultados']:
                self.salvar_resultados()
            
            # 4. Exibir resultados
            self.exibir_resultados()
            
            return True
            
        except Exception as e:
            print(f"❌ Erro no sistema: {e}")
            return False
    
    def salvar_resultados(self):
        """Salva resultados em arquivos JSON"""
        try:
            # Criar pasta de resultados se não existir
            pasta_resultados = current_dir / "resultados"
            pasta_resultados.mkdir(exist_ok=True)
            
            # Salvar resultados da análise
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Salvar dados da análise (sem modelos ML para evitar problemas de serialização)
            resultados_salvar = self.resultados.copy()
            if 'modelos_treinados' in resultados_salvar:
                # Remover objetos não serializáveis
                for nome_modelo, dados_modelo in resultados_salvar['modelos_treinados'].items():
                    if 'modelo' in dados_modelo:
                        del dados_modelo['modelo']
                    if 'scaler' in dados_modelo:
                        del dados_modelo['scaler']
            
            # Salvar resultados
            arquivo_resultados = pasta_resultados / f"analise_dicon_{timestamp}.json"
            with open(arquivo_resultados, 'w', encoding='utf-8') as f:
                json.dump(resultados_salvar, f, ensure_ascii=False, indent=2, default=str)
            
            # Salvar mensagens
            arquivo_mensagens = pasta_resultados / f"mensagens_whatsapp_{timestamp}.json"
            with open(arquivo_mensagens, 'w', encoding='utf-8') as f:
                json.dump(self.mensagens, f, ensure_ascii=False, indent=2)
            
            print(f"💾 Resultados salvos em: {pasta_resultados}")
            print(f"📁 Análise: {arquivo_resultados.name}")
            print(f"📱 Mensagens: {arquivo_mensagens.name}")
            
        except Exception as e:
            print(f"⚠️ Erro ao salvar resultados: {e}")
    
    def exibir_resultados(self):
        """Exibe resultados no console"""
        if not self.resultados or not self.mensagens:
            print("❌ Nenhum resultado para exibir")
            return
        
        print("\n" + "=" * 60)
        print("📊 RESULTADOS DA ANÁLISE COMPLETA DICON")
        print("=" * 60)
        
        # 1. Resumo executivo
        print("\n🎯 RESUMO EXECUTIVO:")
        print("-" * 40)
        
        if self.resultados['previsao']:
            previsao = self.resultados['previsao']
            print(f"🔮 PREVISÃO PRÓXIMO MÊS: R$ {previsao['previsao_faturamento']:,.2f}")
            print(f"📊 CONFIANÇA DO MODELO: {previsao['metricas_modelo']['r2_ajustado']:.2f}")
            print(f"📈 INTERVALO: R$ {previsao['limite_inferior']:,.2f} - R$ {previsao['limite_superior']:,.2f}")
        
        analise = self.resultados['analise_estatistica']
        print(f"📈 TENDÊNCIA: {'↗️ CRESCENTE' if analise['tendencia']['tendencia_crescente'] else '↘️ DECRESCENTE'}")
        print(f"💪 FORÇA: {analise['tendencia']['forca_tendencia']:.2f}")
        
        # 2. Dados do mês atual
        if self.resultados['dados_mes_atual'] is not None:
            dados_atual = self.resultados['dados_mes_atual']
            print(f"\n📅 MÊS ATUAL:")
            print(f"💰 Faturamento: R$ {dados_atual.get('FATURAMENTO_BRUTO', 0):,.2f}")
            print(f"📋 Pedidos: {dados_atual.get('QTD_PEDIDOS', 0)}")
            print(f"👥 Clientes: {dados_atual.get('QTD_CLIENTES', 0)}")
        
        # 3. Estatísticas avançadas
        if self.config['mostrar_detalhes_tecnicos']:
            print(f"\n🔬 DETALHES TÉCNICOS:")
            print(f"📊 Dados analisados: {len(self.resultados['dados_historicos'])} meses")
            print(f"🤖 Modelos treinados: {len(self.resultados['modelos_treinados'])}")
            
            if analise.get('sazonalidade'):
                print(f"📅 Sazonalidade: {'SIM' if analise['sazonalidade'].get('componente_sazonal', 0) > 0 else 'NÃO'}")
            
            if analise.get('outliers'):
                outliers = analise['outliers']
                print(f"⚠️ Outliers: {outliers['quantidade']} ({outliers['percentual']:.1f}%)")
        
        # 4. Mensagens WhatsApp disponíveis
        print(f"\n📱 MENSAGENS WHATSAPP GERADAS:")
        print("-" * 40)
        for tipo, mensagem in self.mensagens.items():
            print(f"• {tipo.replace('_', ' ').title()}")
        
        # 5. Mensagem principal (resumida)
        print(f"\n💬 MENSAGEM PRINCIPAL (PRIMEIRAS 300 CHARS):")
        print("-" * 40)
        mensagem_principal = self.mensagens.get('principal', '')
        print(mensagem_principal[:300] + "..." if len(mensagem_principal) > 300 else mensagem_principal)
        
        print("\n" + "=" * 60)
        print("✅ SISTEMA COMPLETO DICON - ANÁLISE FINALIZADA!")
        print("=" * 60)
    
    def gerar_mensagem_especifica(self, tipo_mensagem):
        """Gera uma mensagem específica"""
        if not self.mensagens:
            print("❌ Execute a análise completa primeiro")
            return None
        
        if tipo_mensagem not in self.mensagens:
            print(f"❌ Tipo de mensagem '{tipo_mensagem}' não disponível")
            print(f"📱 Tipos disponíveis: {list(self.mensagens.keys())}")
            return None
        
        return self.mensagens[tipo_mensagem]
    
    def copiar_mensagem_clipboard(self, tipo_mensagem):
        """Copia mensagem para clipboard (Windows)"""
        try:
            import pyperclip
            mensagem = self.gerar_mensagem_especifica(tipo_mensagem)
            if mensagem:
                pyperclip.copy(mensagem)
                print(f"📋 Mensagem '{tipo_mensagem}' copiada para clipboard!")
                return True
        except ImportError:
            print("⚠️ pyperclip não instalado. Instale com: pip install pyperclip")
        except Exception as e:
            print(f"❌ Erro ao copiar para clipboard: {e}")
        
        return False
    
    def menu_interativo(self):
        """Menu interativo para o usuário"""
        while True:
            print("\n" + "=" * 60)
            print("🎯 SISTEMA COMPLETO DICON - MENU PRINCIPAL")
            print("=" * 60)
            print("1. 🚀 Executar análise completa")
            print("2. 📱 Ver mensagem específica")
            print("3. 📋 Copiar mensagem para clipboard")
            print("4. ⚙️ Configurações")
            print("5. 📊 Ver resultados salvos")
            print("6. 🧪 Teste rápido")
            print("0. ❌ Sair")
            print("-" * 60)
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "1":
                print("\n🚀 Executando análise completa...")
                self.executar_analise_completa()
                
            elif opcao == "2":
                if not self.mensagens:
                    print("❌ Execute a análise completa primeiro (opção 1)")
                    continue
                
                print("\n📱 Tipos de mensagem disponíveis:")
                for i, tipo in enumerate(self.mensagens.keys(), 1):
                    print(f"{i}. {tipo.replace('_', ' ').title()}")
                
                try:
                    escolha = int(input("Escolha o tipo (número): ")) - 1
                    tipos = list(self.mensagens.keys())
                    if 0 <= escolha < len(tipos):
                        tipo_escolhido = tipos[escolha]
                        mensagem = self.mensagens[tipo_escolhido]
                        print(f"\n📱 {tipo_escolhido.upper()}:")
                        print("-" * 40)
                        print(mensagem)
                        print("-" * 40)
                    else:
                        print("❌ Opção inválida")
                except ValueError:
                    print("❌ Digite um número válido")
                
            elif opcao == "3":
                if not self.mensagens:
                    print("❌ Execute a análise completa primeiro (opção 1)")
                    continue
                
                print("\n📋 Tipos de mensagem para clipboard:")
                for i, tipo in enumerate(self.mensagens.keys(), 1):
                    print(f"{i}. {tipo.replace('_', ' ').title()}")
                
                try:
                    escolha = int(input("Escolha o tipo (número): ")) - 1
                    tipos = list(self.mensagens.keys())
                    if 0 <= escolha < len(tipos):
                        tipo_escolhido = tipos[escolha]
                        self.copiar_mensagem_clipboard(tipo_escolhido)
                    else:
                        print("❌ Opção inválida")
                except ValueError:
                    print("❌ Digite um número válido")
                
            elif opcao == "4":
                print("\n⚙️ CONFIGURAÇÕES ATUAIS:")
                for chave, valor in self.config.items():
                    print(f"• {chave}: {valor}")
                
                print("\nPara alterar, edite o arquivo sistema_completo_dicon.py")
                
            elif opcao == "5":
                pasta_resultados = current_dir / "resultados"
                if pasta_resultados.exists():
                    arquivos = list(pasta_resultados.glob("*.json"))
                    if arquivos:
                        print(f"\n📊 Resultados salvos ({len(arquivos)} arquivos):")
                        for arquivo in sorted(arquivos, key=lambda x: x.stat().st_mtime, reverse=True):
                            tamanho = arquivo.stat().st_size / 1024  # KB
                            print(f"• {arquivo.name} ({tamanho:.1f} KB)")
                    else:
                        print("📁 Nenhum resultado salvo encontrado")
                else:
                    print("📁 Pasta de resultados não criada ainda")
                
            elif opcao == "6":
                print("\n🧪 Executando teste rápido...")
                self.teste_rapido()
                
            elif opcao == "0":
                print("\n👋 Sistema DICON encerrado. Até logo!")
                break
                
            else:
                print("❌ Opção inválida. Tente novamente.")
    
    def teste_rapido(self):
        """Teste rápido com dados simulados"""
        print("🧪 TESTE RÁPIDO - DADOS SIMULADOS")
        print("-" * 40)
        
        # Dados de teste
        dados_teste = {
            'previsao': {
                'previsao_faturamento': 1800000.00,
                'limite_inferior': 1650000.00,
                'limite_superior': 1950000.00,
                'metricas_modelo': {'r2_ajustado': 0.87}
            },
            'analise_estatistica': {
                'estatisticas': {'media_faturamento': 1600000.00},
                'tendencia': {
                    'tendencia_crescente': True,
                    'forca_tendencia': 0.82
                },
                'sazonalidade': {'componente_sazonal': 0.18}
            },
            'dados_mes_atual': {
                'FATURAMENTO_BRUTO': 1400000.00,
                'QTD_PEDIDOS': 520,
                'QTD_CLIENTES': 135
            },
            'insights_ia': 'Análise da situação atual: Vendas em crescimento consistente com tendência positiva. Principais fatores: Expansão da base de clientes, lançamento de novos produtos e melhoria na performance da equipe comercial. Recomendações: Manter estratégia de expansão, focar em produtos de alto valor e continuar investindo no desenvolvimento da equipe. Pontos de atenção: Monitorar sazonalidade e manter controle de qualidade. Cenários: Otimista (R$ 2.000.000), Realista (R$ 1.800.000), Pessimista (R$ 1.600.000).'
        }
        
        # Gerar mensagens
        mensagens_teste = self.gerador_whatsapp.gerar_todas_mensagens(dados_teste)
        
        print("✅ Mensagens de teste geradas!")
        print(f"📱 Tipos disponíveis: {list(mensagens_teste.keys())}")
        
        # Mostrar mensagem principal
        if 'principal' in mensagens_teste:
            print(f"\n📱 MENSAGEM PRINCIPAL (PRIMEIRAS 400 CHARS):")
            print("-" * 40)
            mensagem = mensagens_teste['principal']
            print(mensagem[:400] + "..." if len(mensagem) > 400 else mensagem)
        
        print("\n🧪 Teste rápido concluído!")

def main():
    """Função principal"""
    print("🚀 SISTEMA COMPLETO DICON - IA + PREDIÇÃO + WHATSAPP")
    print("=" * 60)
    print("📊 Análise preditiva de vendas com Machine Learning")
    print("🧠 Insights estratégicos com IA (Google Gemini)")
    print("📱 Geração automática de mensagens para WhatsApp")
    print("=" * 60)
    
    # Verificar dependências
    dependencias = [
        'pandas', 'numpy', 'sklearn', 'scipy', 'statsmodels',
        'google.generativeai', 'oracledb'
    ]
    
    print("🔍 Verificando dependências...")
    for dep in dependencias:
        try:
            __import__(dep)
            print(f"✅ {dep}")
        except ImportError:
            print(f"❌ {dep} - NÃO INSTALADO")
    
    print("\n" + "=" * 60)
    
    # Inicializar sistema
    sistema = SistemaCompletoDICON()
    
    # Menu interativo
    sistema.menu_interativo()

if __name__ == "__main__":
    main()
