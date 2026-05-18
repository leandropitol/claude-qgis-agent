# Changelog

Todas as mudanças notáveis neste projeto serão documentadas aqui.

---

## [1.0.0] — 2026-03-20

### Adicionado
- Interface de chat integrada ao QGIS (painel lateral)
- Geração de código PyQGIS via API Claude (Anthropic)
- Execução direta no ambiente QGIS com revisão prévia
- Detecção automática de CRS e reprojeção para EPSG:31982
- Suporte completo a `QVariant`, `QgsSingleSymbolRenderer` e classes Qt
- Validação de sintaxe antes da execução
- Botão de auto-correção para erros de execução
- Detector de erros silenciosos via `_report_error()`
- Rejeição inteligente de comandos vagos com sugestões
- Bloqueio de operações em camadas XYZ/basemap (Google, OSM)
- Regras para algoritmos GDAL (retorno de caminho vs objeto)
- Compatibilidade com QGIS 3.44 (`QgsRasterCalculatorEntry` em `qgis.analysis`)
- Proibição de `qgis:rastercalculator` — usa `gdal:rastercalculator`
- Namespace completo: 30+ classes QGIS/Qt injetadas no exec

### Corrigido
- `name 'QVariant' is not defined` — import de `PyQt5.QtCore`
- Falso positivo `✅ sucesso` quando código interno captura exceção
- Crash `access violation` por execução em QThread separada
- `'str' object has no attribute 'setName'` em algoritmos GDAL
- `ImportError: QgsRasterCalculatorEntry` no QGIS 3.44+
- Parâmetro EXTENT quebrando em camadas geográficas
- Fórmula `gdal:rastercalculator` com `.astype()` causando travamento
