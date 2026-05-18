# 🤖 Claude QGIS Agent

Plugin QGIS que integra o modelo **Claude (Anthropic)** para controlar o QGIS via **linguagem natural em português**.

> **"Adicione buffer de 50m na camada ativa"** → Claude gera e executa o PyQGIS automaticamente.

---

## ✨ Funcionalidades

- 💬 Interface de chat integrada ao QGIS (painel lateral)
- 🧠 Interpreta comandos em **português natural**
- ⚡ Gera e executa código **PyQGIS** diretamente
- 📋 Permite revisar o código antes de executar
- 🔁 Mantém contexto da conversa para comandos encadeados
- ⚙ Configuração de contexto de projeto personalizado
- 🔒 API Key armazenada localmente nas configurações QGIS

---

## 📦 Instalação

### Passo 1 — Instalar o plugin

1. Abra o QGIS
2. Menu: **Plugins > Gerenciar e Instalar Plugins**
3. Clique em **"Instalar a partir de ZIP"**
4. Selecione o arquivo `claude_qgis_agent.zip`
5. Clique em **Instalar Plugin**

### Passo 2 — Configurar a API Key

1. Clique no ícone 🤖 na barra de ferramentas ou menu **Plugins > Claude QGIS Agent**
2. Clique em **⚙ Config**
3. Cole sua **Anthropic API Key** (obtenha em [console.anthropic.com](https://console.anthropic.com/))
4. Clique em **Salvar**

---

## 🚀 Como usar

1. Abra o painel do Claude Agent (ícone na toolbar)
2. Digite um comando em português no campo de texto
3. Pressione **Enter** ou clique **Enviar**
4. Revise o código gerado na área inferior
5. Clique **▶ Executar no QGIS**

### Exemplos de comandos

```
Reprojete a camada ativa para EPSG:31982
Calcule a área de todos os polígonos em hectares e adicione como campo "area_ha"
Adicione buffer de 30 metros na camada selecionada
Carregue o arquivo /dados/imovel.kml
Liste todas as camadas carregadas no projeto
Faça um clip da camada "talhoes" usando a camada "limite_propriedade"
Exporte a camada ativa como shapefile em /saida/resultado.shp
Calcule o centroide de cada feição e crie nova camada
Selecione todas as feições com area_ha > 10
Dissolva a camada por campo "codigo_car"
```

---

## ⚙ Configuração avançada

No diálogo de configurações, você pode adicionar um **contexto de projeto** que será enviado ao Claude junto com cada comando. Exemplo:

```
Projeto de inventário florestal em Pinus elliottii no Rio Grande do Sul.
Projeção padrão: EPSG:31982 (SIRGAS 2000 UTM Zona 22S).
Camadas principais: talhoes, limite, estradas, arvores_amostradas.
```

Isso melhora significativamente a qualidade das respostas para contextos específicos.

---

## 🔐 Segurança

- A API Key é armazenada localmente via `QSettings` (registro/arquivo de config do QGIS)
- Nenhum dado geoespacial é enviado para a API — apenas o texto do comando
- Revise sempre o código gerado antes de executar em projetos de produção

---

## 🛠 Requisitos

- QGIS 3.16 ou superior
- Conexão com a internet
- Conta na Anthropic com API Key ativa

---

## 📝 Changelog

**v1.0.0** — Versão inicial
- Interface de chat integrada
- Geração de código PyQGIS via Claude
- Execução direta no ambiente QGIS
- Configuração de contexto personalizado
- Histórico de conversa para comandos encadeados

---

## 👤 Autor

**Leandro Marques Pitol**  
Alliance Resin Partners / RJ Comércio e Extração de Resinas  
Capivari do Sul / Tavares, RS — Brasil
