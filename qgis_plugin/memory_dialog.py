"""Interactive RAM budget warning dialog with a live stacked availability graphic."""
from math import ceil

from qgis.PyQt.QtCore import QRectF, Qt
from qgis.PyQt.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from qgis.PyQt.QtWidgets import (
    QCheckBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QPushButton,
    QSpinBox, QVBoxLayout, QWidget,
)

from .ui_labels import ui


def _align_center():
    flag = getattr(Qt, "AlignmentFlag", None)
    return flag.AlignCenter if flag is not None else Qt.AlignCenter


def _pen_style(name):
    style = getattr(Qt, "PenStyle", None)
    return getattr(style, name) if style is not None else getattr(Qt, name)


def _no_brush():
    style = getattr(Qt, "BrushStyle", None)
    return style.NoBrush if style is not None else Qt.NoBrush


def _render_antialias():
    hint = getattr(QPainter, "RenderHint", None)
    return hint.Antialiasing if hint is not None else QPainter.Antialiasing


def _format_mem(mib):
    if mib >= 1024.0:
        return f"{mib / 1024.0:.2f} GiB ({mib:.0f} MiB)"
    return f"{mib:.1f} MiB"


def recommended_limit_mib(estimated_mib, current_limit_mib=1024.0):
    target = ceil((float(estimated_mib) * 1.25) / 256.0) * 256
    return max(int(ceil(float(current_limit_mib))), int(target), 1280)


def safe_budget_ceiling_mib(memory_info):
    """Conservative extra RAM budget keeping OS headroom (20% free or >= 2 GiB)."""
    if not memory_info or memory_info.get("total_mib", 0.0) <= 0.0:
        return None
    total = float(memory_info["total_mib"])
    available = max(0.0, float(memory_info["available_mib"]))
    reserve = max(2048.0, total * 0.20)
    used = max(0.0, float(memory_info["used_mib"]))
    return max(0.0, min(available * 0.80, total - used - reserve))


class RamUsageBar(QWidget):
    """Horizontal stacked bar chart updating dynamically with the approved limit."""

    COLOR_USED = QColor("#475569")
    COLOR_EST_OK = QColor("#d97706")
    COLOR_EST_RISK = QColor("#dc2626")
    COLOR_LIMIT_BAND = QColor(217, 119, 6, 70)
    COLOR_FREE = QColor("#0f766e")
    COLOR_BG = QColor("#e2e8f0")
    COLOR_LIMIT = QColor("#0f172a")
    COLOR_SAFE = QColor("#b91c1c")
    COLOR_TEXT = QColor("#334155")

    def __init__(self, *, estimated_mib, limit_mib, memory_info=None, parent=None):
        super().__init__(parent)
        self.estimated_mib = max(0.0, float(estimated_mib))
        self.limit_mib = max(0.0, float(limit_mib))
        self.approved_mib = self.limit_mib
        self.memory_info = memory_info
        self.setMinimumHeight(86)
        self.setMinimumWidth(440)

    def set_approved_limit(self, approved_mib):
        self.approved_mib = max(0.0, float(approved_mib))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(_render_antialias(), True)
        width = float(self.width())
        bar_x, bar_y = 8.0, 24.0
        bar_w = max(40.0, width - 16.0)
        bar_h = 28.0

        info = self.memory_info
        if not info or info.get("total_mib", 0.0) <= 0.0:
            painter.setPen(self.COLOR_TEXT)
            painter.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 5.0, 5.0)
            painter.drawText(
                QRectF(bar_x, bar_y, bar_w, bar_h),
                _align_center(),
                ui("System RAM telemetry is unavailable on this platform."),
            )
            painter.end()
            return

        total = float(info["total_mib"])
        used = max(0.0, float(info["used_mib"]))
        available = max(0.0, float(info["available_mib"]))
        safe_extra = safe_budget_ceiling_mib(info)
        active_need = max(self.estimated_mib, self.approved_mib)
        fits_safe = safe_extra is None or active_need <= safe_extra
        fits_avail = active_need <= available
        est_color = self.COLOR_EST_OK if fits_safe else self.COLOR_EST_RISK
        scale = max(total, used + active_need)

        # Track background
        painter.setPen(_pen_style("NoPen"))
        painter.setBrush(self.COLOR_BG)
        painter.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 5.0, 5.0)

        # Clip segments smoothly to rounded bar track
        painter.save()
        clip_path = QPainterPath()
        clip_path.addRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 5.0, 5.0)
        painter.setClipPath(clip_path)

        x = bar_x
        used_w = bar_w * (used / scale)
        if used_w > 0.5:
            painter.setBrush(self.COLOR_USED)
            painter.drawRect(QRectF(x, bar_y, used_w, bar_h))
            x += used_w

        # Estimated working-set segment
        est_w = bar_w * (self.estimated_mib / scale)
        if est_w > 0.5:
            painter.setBrush(est_color if fits_avail else self.COLOR_EST_RISK)
            painter.drawRect(QRectF(x, bar_y, min(est_w, bar_x + bar_w - x), bar_h))

        # Extra headroom reserved up to the user-approved limit
        if self.approved_mib > self.estimated_mib:
            head_x = x + est_w
            head_w = bar_w * ((self.approved_mib - self.estimated_mib) / scale)
            painter.setBrush(self.COLOR_LIMIT_BAND)
            painter.drawRect(QRectF(head_x, bar_y, min(head_w, bar_x + bar_w - head_x), bar_h))

        # Remaining free RAM beyond approved limit
        rem_start = x + bar_w * (active_need / scale)
        if rem_start < bar_x + bar_w:
            painter.setBrush(self.COLOR_FREE)
            painter.drawRect(QRectF(rem_start, bar_y, (bar_x + bar_w) - rem_start, bar_h))
        painter.restore()

        # Outer border
        painter.setPen(QPen(QColor("#94a3b8"), 1.0))
        painter.setBrush(_no_brush())
        painter.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 5.0, 5.0)

        font = QFont(painter.font())
        font.setPointSize(max(7, font.pointSize() - 1))
        painter.setFont(font)

        # Safe ceiling marker (recommended max not to cross)
        if safe_extra is not None and safe_extra > 0.0:
            safe_x = bar_x + bar_w * min(1.0, (used + safe_extra) / scale)
            painter.setPen(QPen(self.COLOR_SAFE, 1.8, _pen_style("DotLine")))
            painter.drawLine(int(safe_x), int(bar_y - 4), int(safe_x), int(bar_y + bar_h + 4))
            painter.setPen(self.COLOR_SAFE)
            sx = max(bar_x, min(safe_x - 55.0, bar_x + bar_w - 110.0))
            painter.drawText(QRectF(sx, 2.0, 110.0, 16.0), _align_center(), ui("Safe ceiling"))

        # Approved limit marker (moves dynamically with spinbox/presets)
        limit_x = bar_x + bar_w * min(1.0, (used + self.approved_mib) / scale)
        painter.setPen(QPen(self.COLOR_LIMIT, 2.0, _pen_style("DashLine")))
        painter.drawLine(int(limit_x), int(bar_y - 6), int(limit_x), int(bar_y + bar_h + 6))
        painter.setPen(self.COLOR_LIMIT)
        lbl = f"{ui('Approved limit')}: {self.approved_mib:.0f} MiB"
        lx = max(bar_x, min(limit_x - 75.0, bar_x + bar_w - 160.0))
        painter.drawText(QRectF(lx, bar_y + bar_h + 5.0, 160.0, 15.0), _align_center(), lbl)

        # Compact legend at bottom
        legend_y = bar_y + bar_h + 23.0
        items = [
            (self.COLOR_USED, ui("Used RAM")),
            (est_color if fits_avail else self.COLOR_EST_RISK, ui("Estimated job")),
            (self.COLOR_FREE, ui("Free after job")),
        ]
        cx = bar_x
        step = bar_w / 3.0
        for color, text in items:
            painter.setPen(_pen_style("NoPen"))
            painter.setBrush(color)
            painter.drawRect(QRectF(cx, legend_y + 2.0, 10.0, 10.0))
            painter.setPen(self.COLOR_TEXT)
            painter.drawText(QRectF(cx + 15.0, legend_y - 1.0, step - 18.0, 16.0), text)
            cx += step
        painter.end()


class MemoryBudgetDialog(QDialog):
    """Modal dialog allowing the user to review RAM availability and raise the limit."""

    def __init__(self, memory_error, *, memory_info=None, parent=None):
        super().__init__(parent)
        self.memory_error = memory_error
        self.memory_info = memory_info
        self.setWindowTitle(ui("MorphoDEM — RAM limit exceeded"))
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)
        heading = QLabel(
            f"<b>{ui('This full-grid product exceeds the current RAM safety limit.')}</b>"
        )
        heading.setWordWrap(True)
        layout.addWidget(heading)

        self.bar = RamUsageBar(
            estimated_mib=memory_error.estimated_mib,
            limit_mib=memory_error.limit_mib,
            memory_info=memory_info,
            parent=self,
        )
        layout.addWidget(self.bar)

        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # Optional collapsible advanced section (progressive disclosure)
        self.advanced_panel = QWidget(self)
        adv_layout = QVBoxLayout(self.advanced_panel)
        adv_layout.setContentsMargins(0, 6, 0, 0)

        form = QFormLayout()
        form.addRow(ui("Grid size:"), QLabel(f"{memory_error.rows:,} × {memory_error.cols:,} px"))
        form.addRow(ui("Estimated working-set:"), QLabel(f"<b>{_format_mem(memory_error.estimated_mib)}</b>"))
        form.addRow(ui("Current limit:"), QLabel(_format_mem(memory_error.limit_mib)))
        self.after_label = QLabel("—")
        if memory_info and memory_info.get("total_mib", 0.0) > 0.0:
            form.addRow(ui("Total system RAM:"), QLabel(_format_mem(float(memory_info["total_mib"]))))
            form.addRow(ui("Available RAM now:"), QLabel(_format_mem(float(memory_info["available_mib"]))))
            form.addRow(ui("Projected free RAM:"), self.after_label)
        adv_layout.addLayout(form)

        rec = recommended_limit_mib(memory_error.estimated_mib, memory_error.limit_mib)
        self.limit_spin = QSpinBox(self.advanced_panel)
        self.limit_spin.setRange(int(ceil(memory_error.estimated_mib)), 1_048_576)
        self.limit_spin.setSingleStep(256)
        self.limit_spin.setSuffix(" MiB")
        self.limit_spin.setValue(max(rec, int(ceil(memory_error.estimated_mib))))
        spin_row = QFormLayout()
        spin_row.addRow(ui("New limit for this run:"), self.limit_spin)
        adv_layout.addLayout(spin_row)

        presets_row = QHBoxLayout()
        min_needed = int(ceil(memory_error.estimated_mib))
        for label, value in (
            (ui("Recommended"), max(rec, min_needed)),
            ("2 GiB", 2048),
            ("4 GiB", 4096),
            ("8 GiB", 8192),
        ):
            btn = QPushButton(label, self.advanced_panel)
            btn.setEnabled(value >= min_needed)
            btn.clicked.connect(lambda _checked=False, v=value: self.limit_spin.setValue(v))
            presets_row.addWidget(btn)
        presets_row.addStretch(1)
        adv_layout.addLayout(presets_row)

        self.remember_check = QCheckBox(ui("Remember this limit for the current QGIS session"))
        self.remember_check.setChecked(True)
        adv_layout.addWidget(self.remember_check)

        tip = QLabel(
            ui("Tip: for low-RAM PCs, windowed products such as Multidirectional hillshade or "
               "MDOW hillshade process block-by-block without loading the entire grid.")
        )
        tip.setWordWrap(True)
        tip.setStyleSheet("color: #475569; font-size: 9pt;")
        adv_layout.addWidget(tip)

        self.advanced_panel.setVisible(False)
        layout.addWidget(self.advanced_panel)

        self.limit_spin.valueChanged.connect(self._on_limit_changed)
        self._on_limit_changed(self.limit_spin.value())

        buttons = QHBoxLayout()
        self.advanced_btn = QPushButton(ui("Advanced options…"), self)
        self.advanced_btn.clicked.connect(self._toggle_advanced)
        buttons.addWidget(self.advanced_btn)
        buttons.addStretch(1)
        cancel_btn = QPushButton(ui("Cancel"), self)
        cancel_btn.clicked.connect(self.reject)
        safe_gib = self.limit_spin.value() / 1024.0
        self.allow_btn = QPushButton(f"{ui('Allow safe limit')} ({safe_gib:.1f} GiB)", self)
        self.allow_btn.setDefault(True)
        self.allow_btn.clicked.connect(self.accept)
        buttons.addWidget(cancel_btn)
        buttons.addWidget(self.allow_btn)
        layout.addLayout(buttons)

    def _toggle_advanced(self):
        expanded = not self.advanced_panel.isVisible()
        self.advanced_panel.setVisible(expanded)
        self.advanced_btn.setText(
            ui("Hide advanced options") if expanded else ui("Advanced options…")
        )
        self.allow_btn.setText(
            ui("Allow and run") if expanded else
            f"{ui('Allow safe limit')} ({self.limit_spin.value() / 1024.0:.1f} GiB)"
        )
        self.adjustSize()

    def _on_limit_changed(self, value):
        val = float(value)
        self.bar.set_approved_limit(val)
        info = self.memory_info
        if not info or info.get("total_mib", 0.0) <= 0.0:
            self.status_label.setText("")
            return
        avail = float(info["available_mib"])
        safe_extra = safe_budget_ceiling_mib(info)
        after = avail - max(float(self.memory_error.estimated_mib), val)
        self.after_label.setText(_format_mem(after) if after >= 0 else f"-{_format_mem(abs(after))}")
        if after < 0:
            self.after_label.setStyleSheet("color: #dc2626; font-weight: bold;")
            self.status_label.setStyleSheet("color: #dc2626; font-weight: bold;")
            self.status_label.setText(ui("Warning: exceeds available RAM (risk of paging or crash)."))
        elif safe_extra is not None and val > safe_extra:
            self.after_label.setStyleSheet("color: #b45309; font-weight: bold;")
            self.status_label.setStyleSheet("color: #b45309;")
            self.status_label.setText(ui("Tight: close heavy applications before running."))
        else:
            self.after_label.setStyleSheet("color: #0f766e; font-weight: bold;")
            self.status_label.setStyleSheet("color: #0f766e;")
            self.status_label.setText(ui("Safe: fits comfortably in available RAM."))

    def approved_limit_mb(self):
        return int(self.limit_spin.value())

    def remember_for_session(self):
        return bool(self.remember_check.isChecked())
