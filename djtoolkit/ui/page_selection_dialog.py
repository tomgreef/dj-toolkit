"""Dialog for choosing which pages appear in the sidebar."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..settings import ALL_PAGE_KEYS
from . import theme

PAGE_OPTIONS: list[tuple[str, str, str]] = [
    ("acapella", "Acapella prep", "Lock beat grids, mark vocal entry, export with count-in"),
    ("spotify", "Spotify sync", "Turn music folders into Spotify playlists"),
    ("tutorials", "Tutorials", "Walkthrough guides and workflow tips"),
    ("requests", "Requests", "Vote on upcoming features and report bugs"),
]


class PageSelectionDialog(QDialog):
    """Lets the DJ choose which sidebar pages are visible."""

    def __init__(self, selected_keys: list[str], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Page selection")
        self.setMinimumWidth(460)
        self._chosen: list[str] = list(selected_keys) if selected_keys else list(ALL_PAGE_KEYS)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(theme.SP["xl"], theme.SP["xl"], theme.SP["xl"], theme.SP["lg"])
        outer.setSpacing(theme.SP["md"])

        title = QLabel("Page selection")
        title.setObjectName("h2")
        sub = QLabel("Choose which pages appear in the sidebar. Change this anytime from Choose pages...")
        sub.setObjectName("sub")
        sub.setWordWrap(True)
        outer.addWidget(title)
        outer.addWidget(sub)

        outer.addSpacing(theme.SP["xs"])

        self._checks: dict[str, QCheckBox] = {}
        active = set(self._chosen)
        for key, label, desc in PAGE_OPTIONS:
            row = QWidget()
            rl = QVBoxLayout(row)
            rl.setContentsMargins(0, theme.SP["xs"], 0, theme.SP["xs"])
            rl.setSpacing(2)

            cb = QCheckBox(label)
            cb.setChecked(key in active)
            cb.setAccessibleName(f"{label} — {desc}")
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            cb.toggled.connect(self._on_toggle)

            hint = QLabel(desc)
            hint.setObjectName("hint")
            hint.setWordWrap(True)
            hint.setContentsMargins(26, 0, 0, 0)

            rl.addWidget(cb)
            rl.addWidget(hint)
            outer.addWidget(row)
            self._checks[key] = cb

        outer.addSpacing(theme.SP["sm"])

        actions = QHBoxLayout()
        actions.setSpacing(theme.SP["sm"])

        self.reset_btn = QPushButton("Reset to default")
        self.reset_btn.setObjectName("ghost")
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.setAccessibleName("Reset to default")
        self.reset_btn.clicked.connect(self._reset_default)

        self.show_all_btn = QPushButton("Show everything")
        self.show_all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.show_all_btn.setAccessibleName("Show everything")
        self.show_all_btn.clicked.connect(self._show_everything)

        self.apply_btn = QPushButton("Show these pages")
        self.apply_btn.setObjectName("primary")
        self.apply_btn.setDefault(True)
        self.apply_btn.setAutoDefault(True)
        self.apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.apply_btn.setAccessibleName("Show these pages")
        self.apply_btn.clicked.connect(self._apply_selection)

        actions.addWidget(self.reset_btn)
        actions.addStretch(1)
        actions.addWidget(self.show_all_btn)
        actions.addWidget(self.apply_btn)
        outer.addLayout(actions)

        # Explicit Tab focus order across checkboxes and action buttons
        ordered: list[QWidget] = [
            *(self._checks[k] for k, _l, _d in PAGE_OPTIONS),
            self.reset_btn,
            self.show_all_btn,
            self.apply_btn,
        ]
        for a, b in zip(ordered, ordered[1:]):
            QWidget.setTabOrder(a, b)

        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, activated=self._show_everything)
        self._on_toggle()

    def selected_pages(self) -> list[str]:
        return list(self._chosen)

    def _current_checked(self) -> list[str]:
        return [key for key, _l, _d in PAGE_OPTIONS if self._checks[key].isChecked()]

    def _on_toggle(self) -> None:
        self.apply_btn.setEnabled(len(self._current_checked()) > 0)

    def _reset_default(self) -> None:
        for cb in self._checks.values():
            cb.setChecked(True)

    def _show_everything(self) -> None:
        self._chosen = list(ALL_PAGE_KEYS)
        self.accept()

    def _apply_selection(self) -> None:
        checked = self._current_checked()
        if not checked:
            return
        self._chosen = checked
        self.accept()

    def reject(self) -> None:
        # Escape / closing defaults to showing everything per design spec
        self._chosen = list(ALL_PAGE_KEYS)
        super().reject()
