# 🤖 Claude QGIS Agent

> **Controle o QGIS com linguagem natural em português usando Inteligência Artificial Claude (Anthropic)**

[![QGIS](https://img.shields.io/badge/QGIS-3.16%2B-green?logo=qgis)](https://qgis.org)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://python.org)
[![Anthropic](https://img.shields.io/badge/API-Anthropic%20Claude-orange)](https://anthropic.com)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

---

## ✨ O que é

Plugin para QGIS que integra o modelo **Claude (Anthropic)** diretamente ao ambiente de geoprocessamento. Você digita um comando em português — o agente gera e executa o código PyQGIS automaticamente, em segundos.

**Sem programação. Sem decorar algoritmos. Sem cliques infinitos.**

```
"Reprojete a camada ativa para EPSG:31982"
"Divida a fazenda em talhões de 20 hectares"
"Calcule a área em hectares e salve no campo area_ha"
"Gere pontos aleatórios — 1 por hectare dentro dos talhões"
"Pinte a camada de verde escuro com bordas pretas"
```

---

## 🖼 Demonstração

[![Assista ao vídeo demonstrativo](https://img.youtube.com/vi/pqbIaQMukLU/0.jpg)](https://www.youtube.com/watch?v=pqbIaQMukLU)

---

## 🚀 Instalação

### Pré-requisitos
- QGIS 3.16 ou superior
- Chave de API Anthropic ([obtenha aqui](https://console.anthropic.com/))

### Instalar o plugin

1. Faça o download do arquivo `claude_qgis_agent.zip` na [página de releases](../../releases)
2. No QGIS: **Complementos → Gerenciar e Instalar Complementos → Instalar a partir de ZIP**
3. Selecione o arquivo baixado e clique em **Instalar Complemento**

### Configurar a API Key

1. Clique no ícone 🤖 na barra de ferramentas ou acesse **Complementos → Claude QGIS Agent**
2. Clique em **⚙ Config**
3. Cole sua **Anthropic API Key** no campo indicado
4. Clique em **Salvar**

---

## 💬 Exemplos de Comandos

### Operações básicas
```
Reprojete a camada ativa para EPSG 31982
Calcule a área em hectares de cada feição e salve no campo area_ha
Adicione um buffer de 50 metros na camada ativa
Liste todas as camadas carregadas no projeto
Renomeie a camada ativa para Fazenda_UTM
```

### Inventário florestal
```
Divida a fazenda em talhões de 20 hectares usando grid regular
Gere pontos de amostragem sistemática a cada 50 metros
Crie parcelas de 400m² para inventário dentro da camada ativa
Calcule o perímetro em metros de cada talhão
```

### Imóvel rural / CAR
```
Carregue o KML em C:/dados/imovel.kml
Gere buffer de 30m ao longo dos cursos d'água identificados
Verifique se a Reserva Legal representa ao menos 20% da área
Exporte a camada ativa como shapefile em C:/saida/resultado.shp
```

### Análise de imagens
```
Recorte o raster bibii usando o polígono da camada Fazenda_UTM
Extraia as curvas de nível com intervalo de 10 metros do raster ativo
Calcule o brilho médio das 3 bandas RGB e salve como raster_brilho
Reclassifique o raster em 4 classes: 0-60, 60-120, 120-180, 180-255
```

### Visualização
```
Pinte a camada ativa de verde escuro com bordas pretas
Aplique transparência de 50% na camada ativa
Colora a camada por campo uso_solo com cores diferentes por categoria
```

---

## ⚙ Funcionalidades

| Recurso | Descrição |
|---|---|
| 💬 Chat integrado | Painel lateral com histórico de conversa |
| 🧠 Contexto acumulado | Comandos encadeados mantêm contexto |
| 👁 Revisão de código | Veja o PyQGIS gerado antes de executar |
| 🔧 Auto-correção | Botão para pedir ao Claude que corrija erros |
| ⚡ Auto-executar | Opção para execução imediata sem confirmação |
| 🌍 CRS automático | Detecta e reprojeta camadas geográficas automaticamente |
| 📋 Copiar código | Copie o código gerado para usar no Console Python |

---

## 🏗 Arquitetura

```
claude_qgis_agent/
├── __init__.py          # Entry point do plugin QGIS
├── plugin.py            # Classe principal, integração com toolbar/menu
├── dock_widget.py       # Interface de chat (painel lateral)
├── claude_api.py        # Integração com api.anthropic.com/v1/messages
├── settings_dialog.py   # Configuração de API Key e preferências
├── metadata.txt         # Metadados para o gerenciador de plugins QGIS
└── icons/
    └── icon.png         # Ícone do plugin
```

---

## 🔐 Segurança e Privacidade

- A API Key é armazenada localmente via `QSettings` (configurações do QGIS)
- **Nenhum dado geoespacial é enviado à API** — apenas o texto do comando
- Todo código gerado pode ser revisado antes de executar
- Recomendado revisar código antes de executar em projetos de produção

---

## 🛠 Desenvolvimento

### Estrutura técnica

O plugin utiliza:
- **PyQGIS** para integração com o ambiente QGIS
- **API Anthropic** (`claude-sonnet-4-20250514`) para geração de código
- **PyQt5** para interface gráfica (dock widget)
- `urllib` nativo para chamadas HTTP (sem dependências externas)

### Contribuindo

1. Fork este repositório
2. Crie uma branch: `git checkout -b feature/minha-melhoria`
3. Commit: `git commit -m 'Adiciona suporte a X'`
4. Push: `git push origin feature/minha-melhoria`
5. Abra um Pull Request

### Roadmap

- [ ] Modo Fluxo — script multi-etapas para processos completos
- [ ] Integração GeoRural — memorial descritivo ABNT automático
- [ ] Exportação SIGEF/SICAR com validação de topologia
- [ ] Suporte a voz (speech recognition)
- [ ] Publicação no repositório oficial de plugins QGIS

---

## 📋 Requisitos

- QGIS 3.16+
- Python 3.9+
- Conexão com internet
- Conta Anthropic com API Key ativa

---

## 📄 Licença

MIT License — veja [LICENSE](LICENSE) para detalhes.

---

## 👤 Autor

**Leandro Marques Pitol**  
Resinas Jardim — Capivari do Sul / Tavares, RS — Brasil  
GitHub: [@leandropitol](https://github.com/leandropitol)

---

## 🙏 Agradecimentos

- [Anthropic](https://anthropic.com) pela API Claude
- [QGIS](https://qgis.org) pela plataforma de geoprocessamento open source
- Universidade de Pernambuco — alunos que testaram e contribuíram com feedback

---

> **Atenção:** Este plugin requer uma chave de API paga da Anthropic. Para uso acadêmico gratuito, consulte o [Guia de Captação de Recursos](docs/guia_captacao_recursos.md).
