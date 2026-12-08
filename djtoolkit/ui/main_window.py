from __future__ import annotations

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..settings import ALL_PAGE_KEYS, Settings
from . import theme
from .acapella_tab import AcapellaTab
from .page_selection_dialog import PageSelectionDialog
from .requests_tab import RequestsTab
from .setup_guide import SetupGuide
from .sync_tab import SyncTab
from .tutorials_tab import TutorialsTab
from .widgets import AccentPicker, BrandMark, Segmented, bind_icon, keys

SP = theme.SP

# The two looks are named for where they're used (see docs/ux/PERSONA.md): a club booth is dark,
# a day-beach party is sun on the screen.
MODE_TIPS = {
    "dark": "Booth: dark and calm, for clubs and late-night prep.",
    "light": "Daylight: bright and high-contrast, for sunny day parties.",
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DJ Toolkit")
        self.setMinimumSize(1000, 680)
        self.resize(1200, 820)
        self.settings = Settings.load()
        theme.apply(QApplication.instance(), self.settings.theme, self.settings.accent)

        self.acapella = AcapellaTab(self.settings)
        self.sync = SyncTab(self.settings)
        self.sync.openSetupGuide.connect(self.open_guide)
        self.tutorials = TutorialsTab(settings=self.settings)
        self.requests = RequestsTab()

        # ---- sidebar: product name, then destinations, then appearance
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(224)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(SP["md"], SP["lg"], SP["md"], SP["md"])
        sl.setSpacing(2)

        brand = QHBoxLayout()
        brand.setContentsMargins(SP["sm"], 0, 0, SP["md"])
        brand.setSpacing(SP["md"])
        name = QLabel("DJ Toolkit")
        name.setObjectName("brand")
        brand.addWidget(BrandMark(28))
        brand.addWidget(name)
        brand.addStretch(1)
        sl.addLayout(brand)

        self.stack = QStackedWidget()
        self._nav = QButtonGroup(self)
        self._nav.setExclusive(True)
        self._page_keys: list[str] = []
        self._group_entries: list[tuple[QLabel, list[str]]] = []

        pages = [
            (
                "Prep",
                [
                    ("acapella", "Acapella prep", "waveform", self.acapella),
                    ("spotify", "Spotify sync", "playlist", self.sync),
                ],
            ),
            ("Learn", [("tutorials", "Tutorials", "book", self.tutorials)]),
            ("Community", [("requests", "Requests", "upvote", self.requests)]),
        ]
        index = 0
        for group, items in pages:
            lab = QLabel(group)
            lab.setObjectName("navgroup")
            sl.addWidget(lab)
            group_keys: list[str] = []
            for key, label, icon_name, page in items:
                b = QPushButton(label)
                b.setObjectName("nav")
                b.setCheckable(True)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setToolTip(f"{label}  ({keys(f'Ctrl+{index + 1}')})")
                bind_icon(b, icon_name, 18)
                self._nav.addButton(b, index)
                sl.addWidget(b)
                self.stack.addWidget(page)
                QShortcut(QKeySequence(f"Ctrl+{index + 1}"), self, activated=lambda i=index: self.go(i))
                self._page_keys.append(key)
                group_keys.append(key)
                index += 1
            self._group_entries.append((lab, group_keys))
        self._nav.idClicked.connect(self.go)

        sl.addStretch(1)
        ap = QLabel("Appearance")
        ap.setObjectName("navgroup")
        sl.addWidget(ap)
        self.mode = Segmented([("dark", "Booth", "moon"), ("light", "Daylight", "sun")])
        for key, tip in MODE_TIPS.items():
            self.mode._buttons[key].setToolTip(tip)
        self.mode.set_current(self.settings.theme)
        self.mode.changed.connect(self.set_theme)
        sl.addWidget(self.mode)
        self.accents = AccentPicker()
        self.accents.set_current(self.settings.accent)
        self.accents.changed.connect(self.set_accent)
        sl.addWidget(self.accents)

        self.choose_pages_btn = QPushButton("Choose pages...")
        self.choose_pages_btn.setObjectName("ghost")
        self.choose_pages_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.choose_pages_btn.setToolTip("Choose which pages appear in the sidebar")
        self.choose_pages_btn.setAccessibleName("Choose pages...")
        self.choose_pages_btn.clicked.connect(self.open_page_selection)
        sl.addWidget(self.choose_pages_btn)

        # ---- canvas
        canvas = QWidget()
        cl = QVBoxLayout(canvas)
        cl.setContentsMargins(SP["xl"] + 4, SP["xl"], SP["xl"] + 4, SP["md"])
        cl.addWidget(self.stack)

        root = QWidget()
        rl = QHBoxLayout(root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)
        rl.addWidget(side)
        rl.addWidget(canvas, 1)
        self.setCentralWidget(root)
        # never narrower than the widest page needs: sidebar + canvas margins + content + a scrollbar
        need = 224 + 2 * SP["xl"] + max(self.acapella.min_content_width(), 600) + 24
        self.setMinimumWidth(max(1000, need))
        self.apply_visible_pages(save=False)
        self._restore_state()
        root.setFocus()  # no focus ring on launch; Tab reveals it

    # --------------------------------------------------- page visibility
    def _visible_set(self) -> set[str]:
        valid = [k for k in self.settings.visible_pages if k in ALL_PAGE_KEYS]
        if not valid:
            valid = list(ALL_PAGE_KEYS)
            self.settings.visible_pages = valid
        return set(valid)

    def _first_visible_index(self) -> int:
        visible = self._visible_set()
        for idx, key in enumerate(self._page_keys):
            if key in visible:
                return idx
        return 0

    def is_page_visible(self, index: int) -> bool:
        if not (0 <= index < len(self._page_keys)):
            return False
        return self._page_keys[index] in self._visible_set()

    def apply_visible_pages(self, save: bool = True) -> None:
        """Show only selected sidebar pages and hide group headers with no visible items."""
        visible = self._visible_set()
        for idx, key in enumerate(self._page_keys):
            btn = self._nav.button(idx)
            if btn is not None:
                btn.setVisible(key in visible)
        for label, group_keys in self._group_entries:
            label.setVisible(any(k in visible for k in group_keys))
        if not self.is_page_visible(self.stack.currentIndex()):
            self.go(self._first_visible_index(), save=save)
        elif save:
            self.settings.save()

    # --------------------------------------------------- remembered state
    def _restore_state(self) -> None:
        """Open where you left off: same window size and place, same visible page."""
        if self.settings.window:
            self.restoreGeometry(QByteArray.fromBase64(self.settings.window.encode()))
        page = self.settings.last_page if self.is_page_visible(self.settings.last_page) else self._first_visible_index()
        self.go(page, save=False)

    def closeEvent(self, event):  # noqa: N802
        self.settings.window = bytes(self.saveGeometry().toBase64()).decode()
        self.settings.last_page = self.stack.currentIndex()
        self.settings.save()
        self.acapella.shutdown()  # remembers the beats and start you set, and stops the audio
        super().closeEvent(event)

    def go(self, i: int, save: bool = True) -> None:
        if not self.is_page_visible(i):
            return
        self._nav.button(i).setChecked(True)
        self.stack.setCurrentIndex(i)
        if save and self.settings.last_page != i:
            self.settings.last_page = i
            self.settings.save()

    def set_theme(self, mode: str) -> None:
        if mode == self.settings.theme:
            return
        self.settings.theme = mode
        self.settings.save()
        self.mode.set_current(mode)
        theme.apply(QApplication.instance(), mode, self.settings.accent)

    def set_accent(self, key: str) -> None:
        if key == self.settings.accent:
            return
        self.settings.accent = key
        self.settings.save()
        self.accents.set_current(key)
        theme.apply(QApplication.instance(), self.settings.theme, key)

    def open_guide(self) -> None:
        SetupGuide(self.settings, self).exec()
        self.sync.refresh_connection()

    def open_page_selection(self) -> None:
        dlg = PageSelectionDialog(self.settings.visible_pages, self)
        dlg.exec()
        self.settings.visible_pages = dlg.selected_pages()
        self.apply_visible_pages(save=True)
