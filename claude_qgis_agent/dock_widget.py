# -*- coding: utf-8 -*-
"""
Painel principal do Claude QGIS Agent.
Interface de chat para envio de comandos e visualização de código/resultados.
"""

import traceback
from qgis.PyQt.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel,
    QSplitter, QCheckBox, QMessageBox, QSizePolicy
)
from qgis.PyQt.QtCore import Qt, QThread, pyqtSignal, QSettings
from qgis.PyQt.QtGui import QFont, QColor, QPalette, QTextCursor
from qgis.core import Qgis, QgsMessageLog

from .claude_api import generate_pyqgis_code
from .settings_dialog import SettingsDialog


# ─── Worker thread para chamada assíncrona da API ────────────────────────────

class ApiWorker(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, command, api_key, history):
        super().__init__()
        self.command = command
        self.api_key = api_key
        self.history = history

    def run(self):
        result = generate_pyqgis_code(self.command, self.api_key, self.history)
        self.finished.emit(result)


# ─── Dock Widget principal ────────────────────────────────────────────────────

class ClaudeDockWidget(QDockWidget):
    def __init__(self, iface):
        super().__init__("🤖 Claude QGIS Agent")
        self.iface = iface
        self.history = []   # histórico de mensagens para contexto
        self.worker = None
        self._setup_ui()
        self._load_settings()

    # ── Setup da interface ────────────────────────────────────────────────────

    def _setup_ui(self):
        self.setMinimumWidth(360)
        container = QWidget()
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        # ── Barra de título / config ──────────────────────────────────────────
        top_bar = QHBoxLayout()
        title = QLabel("Claude QGIS Agent")
        title.setStyleSheet("font-weight: bold; font-size: 13px; color: #2F7A3C;")
        btn_settings = QPushButton("⚙ Config")
        btn_settings.setFixedWidth(80)
        btn_settings.setStyleSheet("font-size: 11px;")
        btn_settings.clicked.connect(self._open_settings)

        btn_clear = QPushButton("🗑 Limpar")
        btn_clear.setFixedWidth(80)
        btn_clear.setStyleSheet("font-size: 11px;")
        btn_clear.clicked.connect(self._clear_chat)

        top_bar.addWidget(title)
        top_bar.addStretch()
        top_bar.addWidget(btn_settings)
        top_bar.addWidget(btn_clear)
        main_layout.addLayout(top_bar)

        # ── Splitter: chat log + código gerado ───────────────────────────────
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Chat log
        self.chat_log = QTextEdit()
        self.chat_log.setReadOnly(True)
        self.chat_log.setStyleSheet(
            "background: #1E1E2E; color: #CDD6F4; font-family: Consolas, monospace; font-size: 12px;"
            "border-radius: 6px; padding: 6px;"
        )
        self.chat_log.setMinimumHeight(120)
        splitter.addWidget(self.chat_log)

        # Código gerado
        code_container = QWidget()
        code_layout = QVBoxLayout(code_container)
        code_layout.setContentsMargins(0, 0, 0, 0)
        code_layout.setSpacing(4)

        code_label = QLabel("📋 Código PyQGIS gerado:")
        code_label.setStyleSheet("font-size: 11px; color: #888;")
        code_layout.addWidget(code_label)

        self.code_view = QTextEdit()
        self.code_view.setStyleSheet(
            "background: #0D1117; color: #A9DC76; font-family: Consolas, monospace; font-size: 11px;"
            "border: 1px solid #333; border-radius: 4px; padding: 6px;"
        )
        self.code_view.setMinimumHeight(100)
        code_layout.addWidget(self.code_view)

        # Botões de ação
        btn_row = QHBoxLayout()
        self.btn_execute = QPushButton("▶ Executar no QGIS")
        self.btn_execute.setEnabled(False)
        self.btn_execute.setStyleSheet(
            "background: #2F7A3C; color: white; font-weight: bold; padding: 6px; border-radius: 4px;"
            "font-size: 12px;"
        )
        self.btn_execute.clicked.connect(self._execute_code)

        self.btn_copy = QPushButton("📋 Copiar")
        self.btn_copy.setEnabled(False)
        self.btn_copy.setFixedWidth(80)
        self.btn_copy.clicked.connect(self._copy_code)

        self.chk_auto_exec = QCheckBox("Auto-executar")
        self.chk_auto_exec.setStyleSheet("font-size: 11px;")
        self.chk_auto_exec.setToolTip("Executa o código automaticamente após geração")

        self.btn_fix = QPushButton("🔧 Corrigir Código")
        self.btn_fix.setVisible(False)
        self.btn_fix.setStyleSheet(
            "background: #B8860B; color: white; font-weight: bold; padding: 6px; border-radius: 4px;"
            "font-size: 11px;"
        )
        self.btn_fix.clicked.connect(self._fix_code)

        btn_row.addWidget(self.btn_execute)
        btn_row.addWidget(self.btn_copy)
        btn_row.addWidget(self.chk_auto_exec)
        btn_row.addWidget(self.btn_fix)
        code_layout.addLayout(btn_row)

        splitter.addWidget(code_container)
        splitter.setSizes([200, 280])
        main_layout.addWidget(splitter)

        # ── Status bar ────────────────────────────────────────────────────────
        self.status_label = QLabel("Pronto. Digite um comando abaixo.")
        self.status_label.setStyleSheet("font-size: 10px; color: #888; font-style: italic;")
        main_layout.addWidget(self.status_label)

        # ── Input do usuário ──────────────────────────────────────────────────
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText(
            "Ex: adicione um buffer de 50m na camada ativa..."
        )
        self.input_field.setStyleSheet(
            "padding: 8px; border: 2px solid #2F7A3C; border-radius: 6px; font-size: 12px;"
        )
        self.input_field.returnPressed.connect(self._send_command)

        self.btn_send = QPushButton("Enviar")
        self.btn_send.setFixedWidth(70)
        self.btn_send.setStyleSheet(
            "background: #2F7A3C; color: white; font-weight: bold; padding: 8px; "
            "border-radius: 6px; font-size: 12px;"
        )
        self.btn_send.clicked.connect(self._send_command)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.btn_send)
        main_layout.addLayout(input_layout)

        # ── Mensagem de boas-vindas ───────────────────────────────────────────
        self._append_chat("sistema",
            "🌲 Claude QGIS Agent iniciado!\n"
            "Digite um comando em português para controlar o QGIS.\n\n"
            "Exemplos:\n"
            "• 'Reprojete a camada ativa para EPSG:31982'\n"
            "• 'Calcule a área de todos os polígonos em hectares'\n"
            "• 'Adicione buffer de 30 metros na camada selecionada'\n"
            "• 'Carregue o KML /caminho/arquivo.kml'\n"
            "• 'Liste todas as camadas carregadas no projeto'\n\n"
            "⚙ Configure sua chave API em: Config > API Key"
        )

        self.setWidget(container)

    # ── Settings ──────────────────────────────────────────────────────────────

    def _load_settings(self):
        s = QSettings()
        self.api_key = s.value("claude_qgis_agent/api_key", "")
        auto_exec = s.value("claude_qgis_agent/auto_exec", False, type=bool)
        self.chk_auto_exec.setChecked(auto_exec)

    def _open_settings(self):
        dlg = SettingsDialog(self.iface.mainWindow())
        dlg.exec()
        self._load_settings()

    # ── Chat helpers ──────────────────────────────────────────────────────────

    def _append_chat(self, role: str, text: str):
        colors = {
            "usuario": ("#4FC3F7", "Você"),
            "claude":  ("#A9DC76", "Claude"),
            "sistema": ("#FFD700", "Sistema"),
            "erro":    ("#FF6B6B", "Erro"),
            "exec":    ("#CE93D8", "Execução"),
        }
        color, label = colors.get(role, ("#CDD6F4", role))
        html = (
            f'<span style="color:{color}; font-weight:bold;">[{label}]</span> '
            f'<span style="color:#CDD6F4;">{text.replace(chr(10), "<br>")}</span><br>'
        )
        self.chat_log.append(html)
        cursor = self.chat_log.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.chat_log.setTextCursor(cursor)

    def _clear_chat(self):
        self.chat_log.clear()
        self.code_view.clear()
        self.history.clear()
        self.btn_execute.setEnabled(False)
        self.btn_copy.setEnabled(False)
        self._append_chat("sistema", "Chat limpo. Histórico resetado.")

    # ── Envio de comando ──────────────────────────────────────────────────────

    def _send_command(self):
        command = self.input_field.text().strip()
        if not command:
            return

        if not self.api_key:
            QMessageBox.warning(
                self, "API Key não configurada",
                "Configure sua chave Anthropic API em:\n⚙ Config > API Key"
            )
            return

        # ── Detecta múltiplos comandos e avisa o usuário ──────────────────────
        quote_count = command.count('"')
        if quote_count >= 4:  # 2+ pares de aspas = múltiplos comandos
            self._append_chat("sistema",
                "⚠ Detectados múltiplos comandos entre aspas.\n"
                "O Claude executará apenas o PRIMEIRO comando.\n"
                "💡 Dica: envie um comando por vez para melhores resultados."
            )

        self.input_field.clear()
        self.btn_send.setEnabled(False)
        self.btn_execute.setEnabled(False)
        self.btn_copy.setEnabled(False)
        self._append_chat("usuario", command)
        self._set_status("⏳ Consultando Claude...")

        self.worker = ApiWorker(command, self.api_key, list(self.history))
        self.worker.finished.connect(self._on_api_response)
        self.worker.start()

    def _on_api_response(self, result: dict):
        self.btn_send.setEnabled(True)

        if result["error"]:
            self._append_chat("erro", result["error"])
            self._set_status(f"❌ {result['error']}")
            return

        code = result["code"]
        self._append_chat("claude", "Código gerado ✅")
        self.code_view.setPlainText(code)
        self.btn_execute.setEnabled(True)
        self.btn_copy.setEnabled(True)
        self._set_status("✅ Código pronto. Clique em 'Executar' ou revise o código.")

        # Salva no histórico para contexto
        self.history.append({"role": "user", "content": self.chat_log.toPlainText().split("[Você]")[-1].strip()})
        self.history.append({"role": "assistant", "content": code})

        if self.chk_auto_exec.isChecked():
            self._execute_code()

    # ── Execução do código ────────────────────────────────────────────────────

    def _execute_code(self):
        code = self.code_view.toPlainText().strip()
        if not code:
            return

        # ── Validação de sintaxe ANTES de executar ────────────────────────────
        try:
            compile(code, "<claude_generated>", "exec")
        except SyntaxError as se:
            line_no = se.lineno or "?"
            col = se.offset or "?"
            snippet = ""
            lines = code.splitlines()
            if se.lineno and se.lineno <= len(lines):
                snippet = lines[se.lineno - 1].strip()
            
            error_msg = (
                f"⚠ Erro de sintaxe no código gerado (linha {line_no}, col {col}):\n"
                f"  → {snippet}\n\n"
                f"O Claude gerou código incompleto (provavelmente por excesso de comandos "
                f"de uma vez).\n\n"
                f"💡 Dica: Envie UM comando por vez para melhores resultados.\n"
                f"Clique em 'Corrigir Código' para o Claude tentar reparar."
            )
            self._append_chat("erro", error_msg)
            self._set_status(f"⚠ Sintaxe inválida na linha {line_no} — código NÃO executado.")
            
            # Habilita botão de correção
            self.btn_fix.setVisible(True)
            self.btn_fix.setEnabled(True)
            return

        self._set_status("⚙ Executando código...")
        self._append_chat("exec", "Executando código PyQGIS...")

        # ── Namespace completo: QVariant + __builtins__ + todos os objetos comuns ──
        import processing as _proc
        from qgis.core import (
            QgsProject, QgsVectorLayer, QgsRasterLayer, QgsMapLayer,
            QgsCoordinateReferenceSystem, QgsVectorFileWriter,
            QgsField, QgsFeature, QgsGeometry, Qgis,
            QgsWkbTypes, QgsMapLayerType, QgsSpatialIndex,
            QgsPointXY, QgsRectangle, QgsFeatureRequest,
            QgsDistanceArea, QgsCoordinateTransform,
            QgsGraduatedSymbolRenderer, QgsCategorizedSymbolRenderer,
            QgsSingleSymbolRenderer,
            QgsRendererCategory, QgsSymbol, QgsFillSymbol,
            QgsLineSymbol, QgsMarkerSymbol, QgsSimpleMarkerSymbolLayer,
            QgsSimpleFillSymbolLayer, QgsSimpleLineSymbolLayer,
            QgsVectorDataProvider, QgsExpression,
            QgsLayoutManager, QgsPrintLayout,
            QgsRasterBandStats,
        )
        # QgsRasterCalculatorEntry foi movido para qgis.analysis no QGIS 3.18+
        try:
            from qgis.analysis import QgsRasterCalculatorEntry, QgsRasterCalculator
        except ImportError:
            from qgis.core import QgsRasterCalculatorEntry, QgsRasterCalculator
        from qgis.PyQt.QtCore import QVariant
        from qgis.PyQt.QtGui import QColor

        # Detector de erros silenciosos
        _exec_errors = []

        exec_globals = {
            "__builtins__": __builtins__,
            "iface": self.iface,
            "processing": _proc,
            "QgsProject": QgsProject,
            "QgsVectorLayer": QgsVectorLayer,
            "QgsRasterLayer": QgsRasterLayer,
            "QgsMapLayer": QgsMapLayer,
            "QgsCoordinateReferenceSystem": QgsCoordinateReferenceSystem,
            "QgsVectorFileWriter": QgsVectorFileWriter,
            "QgsField": QgsField,
            "QgsFeature": QgsFeature,
            "QgsGeometry": QgsGeometry,
            "Qgis": Qgis,
            "QgsWkbTypes": QgsWkbTypes,
            "QgsMapLayerType": QgsMapLayerType,
            "QgsSpatialIndex": QgsSpatialIndex,
            "QgsPointXY": QgsPointXY,
            "QgsRectangle": QgsRectangle,
            "QgsFeatureRequest": QgsFeatureRequest,
            "QgsDistanceArea": QgsDistanceArea,
            "QgsCoordinateTransform": QgsCoordinateTransform,
            # Renderers — todos os variantes
            "QgsSingleSymbolRenderer": QgsSingleSymbolRenderer,
            "QgsGraduatedSymbolRenderer": QgsGraduatedSymbolRenderer,
            "QgsCategorizedSymbolRenderer": QgsCategorizedSymbolRenderer,
            "QgsRendererCategory": QgsRendererCategory,
            # Símbolos
            "QgsSymbol": QgsSymbol,
            "QgsFillSymbol": QgsFillSymbol,
            "QgsLineSymbol": QgsLineSymbol,
            "QgsMarkerSymbol": QgsMarkerSymbol,
            "QgsSimpleMarkerSymbolLayer": QgsSimpleMarkerSymbolLayer,
            "QgsSimpleFillSymbolLayer": QgsSimpleFillSymbolLayer,
            "QgsSimpleLineSymbolLayer": QgsSimpleLineSymbolLayer,
            # Outros
            "QgsVectorDataProvider": QgsVectorDataProvider,
            "QgsExpression": QgsExpression,
            "QgsLayoutManager": QgsLayoutManager,
            "QgsPrintLayout": QgsPrintLayout,
            "QgsRasterBandStats": QgsRasterBandStats,
            "QgsRasterCalculatorEntry": QgsRasterCalculatorEntry,
            "QgsRasterCalculator": QgsRasterCalculator,
            "QVariant": QVariant,
            "QColor": QColor,
            "_report_error": lambda msg: _exec_errors.append(str(msg)),
        }

        try:
            from qgis.PyQt.QtWidgets import QApplication
            QApplication.processEvents()  # mantém UI responsiva antes de executar
            exec(code, exec_globals)
            QApplication.processEvents()  # atualiza UI após execução

            if _exec_errors:
                for err in _exec_errors:
                    self._append_chat("erro", f"❌ {err}")
                self._set_status(f"❌ {_exec_errors[0]}")
                self.btn_fix.setVisible(True)
                self.btn_fix.setEnabled(True)
            else:
                self._append_chat("exec", "✅ Código executado com sucesso!")
                self._set_status("✅ Executado com sucesso!")
                self.btn_fix.setVisible(False)
                self.iface.messageBar().pushMessage(
                    "Claude QGIS Agent", "Comando executado com sucesso!",
                    level=Qgis.Success, duration=4
                )
        except Exception as e:
            tb = traceback.format_exc()
            lines_tb = [l for l in tb.splitlines() if l.strip()]
            short_tb = "\n".join(lines_tb[-5:])
            self._append_chat("erro", f"❌ Erro em tempo de execução:\n{short_tb}")
            self._set_status(f"❌ Erro: {str(e)}")
            self.btn_fix.setVisible(True)
            self.btn_fix.setEnabled(True)
            QgsMessageLog.logMessage(tb, "Claude QGIS Agent", Qgis.Critical)
            self.iface.messageBar().pushMessage(
                "Claude QGIS Agent", f"Erro: {str(e)}",
                level=Qgis.Critical, duration=6
            )

    def _fix_code(self):
        """Envia o código com erro de volta ao Claude para correção."""
        broken_code = self.code_view.toPlainText().strip()
        if not broken_code:
            return
        fix_prompt = (
            f"O código abaixo gerou um erro. Corrija-o e retorne APENAS o código corrigido, "
            f"completo e funcional, sem markdown:\n\n{broken_code}"
        )
        self._append_chat("usuario", "🔧 Solicitando correção do código...")
        self.btn_fix.setEnabled(False)
        self.btn_send.setEnabled(False)
        self._set_status("⏳ Claude corrigindo o código...")

        self.worker = ApiWorker(fix_prompt, self.api_key, [])
        self.worker.finished.connect(self._on_api_response)
        self.worker.start()

    def _copy_code(self):
        from qgis.PyQt.QtWidgets import QApplication
        QApplication.clipboard().setText(self.code_view.toPlainText())
        self._set_status("📋 Código copiado para a área de transferência!")

    def _set_status(self, msg: str):
        self.status_label.setText(msg)
