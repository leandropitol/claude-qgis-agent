# -*- coding: utf-8 -*-
"""
Diálogo de configurações do Claude QGIS Agent.
Permite configurar a chave API da Anthropic e preferências.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QGroupBox, QCheckBox,
    QTextEdit, QDialogButtonBox
)
from qgis.PyQt.QtCore import QSettings, Qt
from qgis.PyQt.QtGui import QFont


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙ Configurações — Claude QGIS Agent")
        self.setMinimumWidth(480)
        self.setModal(True)
        self._setup_ui()
        self._load()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # ── Título ────────────────────────────────────────────────────────────
        title = QLabel("🤖 Claude QGIS Agent — Configurações")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2F7A3C;")
        layout.addWidget(title)

        # ── API Key ───────────────────────────────────────────────────────────
        grp_api = QGroupBox("Anthropic API Key")
        grp_layout = QVBoxLayout(grp_api)

        info = QLabel(
            "Obtenha sua chave em: <a href='https://console.anthropic.com/'>console.anthropic.com</a>"
        )
        info.setOpenExternalLinks(True)
        info.setStyleSheet("font-size: 11px; color: #666;")
        grp_layout.addWidget(info)

        key_row = QHBoxLayout()
        self.api_key_field = QLineEdit()
        self.api_key_field.setPlaceholderText("sk-ant-api03-...")
        self.api_key_field.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_field.setStyleSheet("padding: 6px; font-family: monospace;")

        self.btn_show = QPushButton("👁")
        self.btn_show.setFixedWidth(36)
        self.btn_show.setCheckable(True)
        self.btn_show.toggled.connect(
            lambda checked: self.api_key_field.setEchoMode(
                QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
            )
        )

        key_row.addWidget(self.api_key_field)
        key_row.addWidget(self.btn_show)
        grp_layout.addLayout(key_row)
        layout.addWidget(grp_api)

        # ── Preferências ──────────────────────────────────────────────────────
        grp_pref = QGroupBox("Preferências")
        pref_layout = QVBoxLayout(grp_pref)

        self.chk_auto_exec = QCheckBox("Auto-executar código gerado (sem confirmação)")
        self.chk_auto_exec.setStyleSheet("font-size: 12px;")
        pref_layout.addWidget(self.chk_auto_exec)

        warn_auto = QLabel("⚠ Use auto-execução somente em projetos de teste.")
        warn_auto.setStyleSheet("font-size: 10px; color: #E6850E; font-style: italic;")
        pref_layout.addWidget(warn_auto)

        layout.addWidget(grp_pref)

        # ── Contexto adicional ────────────────────────────────────────────────
        grp_ctx = QGroupBox("Contexto do Projeto (opcional)")
        ctx_layout = QVBoxLayout(grp_ctx)
        ctx_info = QLabel(
            "Descreva o contexto do seu projeto para o Claude interpretar melhor os comandos.\n"
            "Ex: 'Trabalho com imóveis rurais no RS. CRS padrão: EPSG:31982.'"
        )
        ctx_info.setStyleSheet("font-size: 11px; color: #666;")
        ctx_info.setWordWrap(True)
        ctx_layout.addWidget(ctx_info)

        self.ctx_field = QTextEdit()
        self.ctx_field.setMaximumHeight(80)
        self.ctx_field.setPlaceholderText(
            "Ex: Projeto de inventário florestal em Pinus elliottii, RS. "
            "Projeção padrão EPSG:31982. Camadas em KML e SHP."
        )
        ctx_layout.addWidget(self.ctx_field)
        layout.addWidget(grp_ctx)

        # ── Botões ────────────────────────────────────────────────────────────
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load(self):
        s = QSettings()
        self.api_key_field.setText(s.value("claude_qgis_agent/api_key", ""))
        self.chk_auto_exec.setChecked(
            s.value("claude_qgis_agent/auto_exec", False, type=bool)
        )
        self.ctx_field.setPlainText(
            s.value("claude_qgis_agent/context", "")
        )

    def _save(self):
        s = QSettings()
        s.setValue("claude_qgis_agent/api_key", self.api_key_field.text().strip())
        s.setValue("claude_qgis_agent/auto_exec", self.chk_auto_exec.isChecked())
        s.setValue("claude_qgis_agent/context", self.ctx_field.toPlainText().strip())
        self.accept()
