import math
import random
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QPointF, QRectF, QTimer
from PyQt6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
    QWidget,
)

BASE_DIR = Path(__file__).resolve().parent

GAS_OPEN_THRESHOLD = 50.0     # Ngưỡng gas tự động mở cửa sổ & bật hút mùi
AUTO_SPRAY_DELAY = 1.5        # Giây chờ trước khi tự phun nước khi cháy (Tự động)
EXTINGUISH_DURATION = 3.0     # Giây phun nước để dập lửa và đưa bếp về an toàn
AUTO_VENT_DELAY = 0.6         # Giây chờ để thấy người phản ứng trước khi bắt đầu hút gas
GAS_VENT_DURATION = 4.0       # Giây hút mùi & thoát khí qua cửa sổ về mức an toàn

PERSON_COOK_X = 258.0
PERSON_GAS_X = 216.0
PERSON_EXIT_X = -46.0
PERSON_FOOT_Y = 408.0

THEMES = {
    "modern": {
        "label": "Màu: Sáng bếp 3D",
        "win_bg": "#E8EDF3",
        "panel_bg": "#F1F5F9",
        "panel_border": "#CBD5E1",
        "col_bg": "#E2E8F0",
        "col_border": "#CBD5E1",
        "card_bg": "#FFFFFF",
        "card_border": "#DCE3EC",
        "header_text": "#1E293B",
        "text_main": "#1E293B",
        "text_sub": "#64748B",
        "btn_off_bg": "#E2E8F0",
        "btn_off_txt": "#64748B",
        "btn_active_on": "#B87D4B",
        "btn_active_off": "#334155",
        "mode_auto_bg": "#15803D",
        "mode_manual_bg": "#C2410C",
        "chart_line": "#8A5A32",
        "chart_pred": "#DC2626",
        "chart_grid": "#EEF2F6",
        "chart_axis": "#64748B",
        "safe_txt": "#15803D",
        "warn_txt": "#C2410C",
        "danger_txt": "#DC2626",
        "bar_bg": "#FFFFFF",
        "bar_border": "#CBD5E1",
        "bar_btn_bg": "#F1F5F9",
        "bar_btn_txt": "#1E293B",
        "bar_active": "#B87D4B",
    },
    "pink": {
        "label": "Màu: Hồng gốc",
        "win_bg": "#F9EBF0",
        "panel_bg": "#EB4F86",
        "panel_border": "#FFD6E7",
        "col_bg": "#D63B74",
        "col_border": "#FFA8C9",
        "card_bg": "#FFFFFF",
        "card_border": "#F7C6D9",
        "header_text": "#FFFFFF",
        "text_main": "#4A1530",
        "text_sub": "#8A3A5B",
        "btn_off_bg": "#F7DCE6",
        "btn_off_txt": "#A61E4D",
        "btn_active_on": "#E64980",
        "btn_active_off": "#C2255C",
        "mode_auto_bg": "#2B8A3E",
        "mode_manual_bg": "#D9480F",
        "chart_line": "#C2255C",
        "chart_pred": "#7048E8",
        "chart_grid": "#F5D9E4",
        "chart_axis": "#8A3A5B",
        "safe_txt": "#2B8A3E",
        "warn_txt": "#D9480F",
        "danger_txt": "#C92A2A",
        "bar_bg": "#FFFFFF",
        "bar_border": "#F3B6CE",
        "bar_btn_bg": "#FFF0F6",
        "bar_btn_txt": "#5C1637",
        "bar_active": "#E64980",
    },
}


def build_stylesheet(t: dict) -> str:
    return f"""
    QMainWindow, QWidget#root {{
        background-color: {t['win_bg']};
    }}
    QFrame#header_banner {{
        background-color: #FFFFFF;
        border: 1.5px solid {t['panel_border']};
        border-radius: 12px;
    }}
    QLabel#lbl_uni {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 17px;
        font-weight: bold;
    }}
    QLabel#lbl_faculty, QLabel#lbl_course {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 13px;
        font-weight: bold;
    }}
    QLabel#lbl_student_name, QLabel#lbl_student_id {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 13px;
        font-weight: bold;
    }}
    QFrame#panel_dashboard {{
        background-color: {t['panel_bg']};
        border: 1.5px solid {t['panel_border']};
        border-radius: 14px;
    }}
    QFrame#col_control, QFrame#col_sensor, QFrame#col_chart {{
        background-color: {t['col_bg']};
        border: 1px solid {t['col_border']};
        border-radius: 10px;
    }}
    QFrame#card_mode, QFrame#card_light, QFrame#card_hood, QFrame#card_mist,
    QFrame#card_buzzer, QFrame#card_window,
    QFrame#card_temp, QFrame#card_hum, QFrame#card_gas, QFrame#card_win_status,
    QFrame#card_hint, QFrame#card_chart_temp, QFrame#card_chart_gas {{
        background-color: {t['card_bg']};
        border: 1px solid {t['card_border']};
        border-radius: 9px;
    }}
    QLabel#lbl_hdr_mode, QLabel#lbl_hdr_control, QLabel#lbl_hdr_sensor, QLabel#lbl_hdr_chart {{
        color: {t['header_text']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 11px;
        font-weight: bold;
        padding-left: 2px;
    }}
    QLabel#lbl_light, QLabel#lbl_hood, QLabel#lbl_mist, QLabel#lbl_buzzer, QLabel#lbl_window {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 11px;
        font-weight: 600;
    }}
    QLabel#lbl_temp_title, QLabel#lbl_hum_title, QLabel#lbl_gas_title,
    QLabel#lbl_win_status_title, QLabel#lbl_hint_title {{
        color: {t['text_sub']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 10px;
        font-weight: 600;
    }}
    QLabel#lbl_temp_val, QLabel#lbl_hum_val, QLabel#lbl_gas_val, QLabel#lbl_win_status_val {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 15px;
        font-weight: bold;
    }}
    QLabel#lbl_gas_status {{
        color: {t['safe_txt']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 10px;
        font-weight: 700;
    }}
    QLabel#lbl_hint_body {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 10px;
        line-height: 1.3;
    }}
    QFrame#bar_demo {{
        background-color: {t['bar_bg']};
        border: 1px solid {t['bar_border']};
        border-radius: 10px;
    }}
    QFrame#bar_demo QLabel {{
        color: {t['text_main']};
        font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
        font-size: 11px;
        font-weight: 600;
    }}
    QFrame#bar_demo QPushButton {{
        background-color: {t['bar_btn_bg']};
        color: {t['bar_btn_txt']};
        border: 1px solid {t['bar_border']};
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 11px;
        font-weight: bold;
    }}
    QFrame#bar_demo QPushButton:hover {{
        background-color: {t['col_bg']};
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        border-radius: 3px;
        background: #CBD5E1;
    }}
    QSlider::sub-page:horizontal {{
        height: 6px;
        border-radius: 3px;
        background: {t['bar_active']};
    }}
    QSlider::handle:horizontal {{
        width: 14px;
        height: 14px;
        margin: -4px 0;
        border-radius: 7px;
        background: {t['bar_active']};
        border: 2px solid #FFFFFF;
    }}
    """


def make_icon_pixmap(kind: str, size: int = 26, theme_name: str = "modern") -> QPixmap:
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    s = size / 26.0
    p.scale(s, s)

    c_warm = QColor("#D99126")
    c_blue = QColor("#0284C7")
    c_teal = QColor("#0D9488")
    c_red = QColor("#DC2626")
    c_slate = QColor("#64748B") if theme_name == "modern" else QColor("#8A3A5B")

    if kind == "light":
        p.setPen(QPen(c_warm, 1.8))
        p.setBrush(QColor(217, 145, 38, 55))
        p.drawEllipse(QRectF(6.0, 3.0, 14.0, 14.0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c_slate)
        p.drawRoundedRect(QRectF(9.5, 17.5, 7.0, 4.0), 1.5, 1.5)
        p.setPen(QPen(c_slate, 1.5))
        p.drawLine(QPointF(11.0, 23.0), QPointF(15.0, 23.0))
    elif kind == "hood":
        p.setPen(QPen(c_teal, 2.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QRectF(4.0, 4.0, 18.0, 18.0))
        p.drawArc(QRectF(7.5, 7.5, 11.0, 11.0), 20 * 16, 140 * 16)
        p.drawArc(QRectF(7.5, 7.5, 11.0, 11.0), 200 * 16, 140 * 16)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c_teal)
        p.drawEllipse(QPointF(13.0, 13.0), 2.3, 2.3)
    elif kind == "mist":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c_blue)
        drop = QPainterPath()
        drop.moveTo(13.0, 4.0)
        drop.cubicTo(6.0, 13.0, 6.0, 20.0, 13.0, 22.0)
        drop.cubicTo(20.0, 20.0, 20.0, 13.0, 13.0, 4.0)
        p.drawPath(drop)
        p.setBrush(QColor(255, 255, 255, 155))
        p.drawEllipse(QPointF(10.5, 15.0), 1.6, 2.6)
    elif kind == "buzzer":
        p.setPen(QPen(c_red, 1.8))
        p.setBrush(QColor(220, 38, 38, 50))
        bell = QPainterPath()
        bell.moveTo(6.0, 18.0)
        bell.lineTo(7.5, 10.0)
        bell.cubicTo(7.5, 4.5, 18.5, 4.5, 18.5, 10.0)
        bell.lineTo(20.0, 18.0)
        bell.closeSubpath()
        p.drawPath(bell)
        p.drawLine(QPointF(4.5, 18.0), QPointF(21.5, 18.0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c_red)
        p.drawEllipse(QPointF(13.0, 20.5), 2.2, 2.2)
    elif kind in ("window", "win_status"):
        p.setPen(QPen(c_teal, 1.8))
        p.setBrush(QColor(203, 230, 250, 175))
        p.drawRoundedRect(QRectF(4.0, 5.0, 18.0, 16.0), 2.0, 2.0)
        p.drawLine(QPointF(13.0, 5.0), QPointF(13.0, 21.0))
        p.drawLine(QPointF(4.0, 13.0), QPointF(22.0, 13.0))
        p.setPen(QPen(c_slate, 1.6))
        p.drawLine(QPointF(2.5, 22.0), QPointF(23.5, 22.0))
    elif kind == "temp":
        p.setPen(QPen(c_red, 1.8))
        p.setBrush(QColor(255, 255, 255, 230))
        p.drawRoundedRect(QRectF(10.0, 3.0, 6.0, 14.0), 3.0, 3.0)
        p.setBrush(c_red)
        p.drawEllipse(QPointF(13.0, 19.5), 4.6, 4.6)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(QRectF(11.8, 9.0, 2.4, 9.0))
    elif kind == "hum":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c_blue)
        drop = QPainterPath()
        drop.moveTo(13.0, 3.0)
        drop.cubicTo(5.5, 12.5, 5.5, 21.0, 13.0, 23.0)
        drop.cubicTo(20.5, 21.0, 20.5, 12.5, 13.0, 3.0)
        p.drawPath(drop)
        p.setBrush(QColor(255, 255, 255, 165))
        p.drawEllipse(QPointF(10.5, 15.5), 1.8, 3.0)
    elif kind == "gas":
        p.setPen(QPen(c_slate, 1.5))
        p.setBrush(QColor(148, 163, 184, 100))
        p.drawEllipse(QRectF(4.0, 11.0, 10.0, 8.5))
        p.drawEllipse(QRectF(8.5, 7.0, 10.0, 10.0))
        p.drawEllipse(QRectF(13.5, 11.5, 8.5, 8.0))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(QRectF(8.5, 14.5, 9.0, 5.0))

    p.end()
    return pix


class LineChartWidget(QWidget):
    def __init__(
        self,
        title: str,
        min_y: float,
        max_y: float,
        max_x: int,
        show_pred: bool = False,
        threshold: float | None = None,
    ):
        super().__init__()
        self.title = title
        self.base_min_y = min_y
        self.base_max_y = max_y
        self.max_x = max_x
        self.show_pred = show_pred
        self.threshold = threshold
        self.history: list[float] = []
        self.prediction: list[float] = []
        self.theme = THEMES["modern"]
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(140)

    def set_theme(self, theme: dict):
        self.theme = theme
        self.update()

    def set_data(self, history: list[float], prediction: list[float] | None = None):
        self.history = history
        self.prediction = prediction or []
        self.update()

    def paintEvent(self, event):
        w, h = self.width(), self.height()
        if w < 60 or h < 60:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        left, right, top, bottom = 34, 12, 30, 22
        pw = max(20, w - left - right)
        ph = max(20, h - top - bottom)

        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        p.setPen(QColor(self.theme["text_main"]))
        p.drawText(
            QRectF(8.0, 4.0, w * 0.52, 20.0),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.title,
        )

        p.setFont(QFont("Segoe UI", 7))
        if self.show_pred:
            lx = w - 122.0
            p.setPen(QPen(QColor(self.theme["chart_line"]), 2.0))
            p.drawLine(QPointF(lx, 14.0), QPointF(lx + 14.0, 14.0))
            p.setPen(QColor(self.theme["text_sub"]))
            p.drawText(
                QRectF(lx + 17.0, 4.0, 42.0, 20.0),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                "Thực",
            )
            dash_pen = QPen(QColor(self.theme["chart_pred"]), 2.0, Qt.PenStyle.DashLine)
            dash_pen.setDashPattern([3.0, 2.0])
            p.setPen(dash_pen)
            p.drawLine(QPointF(lx + 56.0, 14.0), QPointF(lx + 70.0, 14.0))
            p.setPen(QColor(self.theme["chart_pred"]))
            p.drawText(
                QRectF(lx + 73.0, 4.0, 42.0, 20.0),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                "LSTM",
            )
        elif self.threshold is not None:
            p.setPen(QColor(self.theme["warn_txt"]))
            p.drawText(
                QRectF(w * 0.45, 4.0, w * 0.52 - 4.0, 20.0),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                f"Ngưỡng: {int(self.threshold)} ppm",
            )

        all_vals = self.history + (self.prediction if self.show_pred else [])
        min_y = self.base_min_y
        max_y = self.base_max_y
        if all_vals:
            d_max = max(all_vals)
            if d_max > max_y - 1.0:
                step = 10.0 if max_y <= 60.0 else 50.0
                max_y = math.ceil((d_max + 2.0) / step) * step
        if max_y <= min_y:
            max_y = min_y + 10.0

        p.setFont(QFont("Segoe UI", 7))
        for i in range(4):
            frac = i / 3.0
            y = top + ph - frac * ph
            val = min_y + frac * (max_y - min_y)
            p.setPen(QPen(QColor(self.theme["chart_grid"]), 1.0))
            p.drawLine(QPointF(float(left), y), QPointF(float(left + pw), y))
            p.setPen(QColor(self.theme["chart_axis"]))
            p.drawText(
                QRectF(0.0, y - 7.0, left - 5.0, 14.0),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                f"{int(round(val))}",
            )

        for x_val in range(0, self.max_x + 1, 10):
            x = left + (x_val / self.max_x) * pw
            p.setPen(QPen(QColor(self.theme["chart_grid"]), 1.0))
            p.drawLine(QPointF(x, float(top)), QPointF(x, float(top + ph)))
            p.setPen(QColor(self.theme["chart_axis"]))
            p.drawText(
                QRectF(x - 10.0, float(top + ph + 3), 20.0, 14.0),
                Qt.AlignmentFlag.AlignCenter,
                str(x_val),
            )

        if self.threshold is not None and min_y < self.threshold <= max_y:
            ty = top + ph - ((self.threshold - min_y) / (max_y - min_y)) * ph
            tpen = QPen(QColor(self.theme["warn_txt"]), 1.2, Qt.PenStyle.DashLine)
            tpen.setDashPattern([4.0, 3.0])
            p.setPen(tpen)
            p.drawLine(QPointF(float(left), ty), QPointF(float(left + pw), ty))

        p.setPen(QPen(QColor(self.theme["chart_axis"]), 1.2))
        p.drawLine(QPointF(float(left), float(top)), QPointF(float(left), float(top + ph)))
        p.drawLine(QPointF(float(left), float(top + ph)), QPointF(float(left + pw), float(top + ph)))

        def to_pt(idx: int, val: float) -> QPointF:
            x = left + min(1.0, max(0.0, idx / self.max_x)) * pw
            y = top + ph - min(1.0, max(0.0, (val - min_y) / (max_y - min_y))) * ph
            return QPointF(x, y)

        if len(self.history) >= 2:
            path = QPainterPath()
            for i, val in enumerate(self.history):
                pt = to_pt(i, val)
                if i == 0:
                    path.moveTo(pt)
                else:
                    path.lineTo(pt)
            p.setPen(QPen(QColor(self.theme["chart_line"]), 2.0, Qt.PenStyle.SolidLine))
            p.drawPath(path)

        if self.show_pred and self.history and self.prediction:
            start_idx = len(self.history) - 1
            pred_path = QPainterPath()
            pred_path.moveTo(to_pt(start_idx, self.history[-1]))
            for j, p_val in enumerate(self.prediction, start=1):
                pred_path.lineTo(to_pt(start_idx + j, p_val))
            dash_pen = QPen(QColor(self.theme["chart_pred"]), 2.0, Qt.PenStyle.DashLine)
            dash_pen.setDashPattern([4.0, 3.0])
            p.setPen(dash_pen)
            p.drawPath(pred_path)

        p.end()


class KitchenSceneWidget(QWidget):
    VW = 640.0
    VH = 460.0

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(460, 340)

        self.use_external = False
        self.external_pix: QPixmap | None = None

        self.light_on = False
        self.hood_on = False
        self.mist_on = False
        self.buzzer_on = False
        self.window_on = False
        self.window_open_frac = 0.0
        self.fire_on = False
        self.flame_scale = 1.0
        self.auto_mode = True
        self.auto_spray_delay = 0.0
        self.extinguish_remaining = 0.0
        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = 0.0
        self.safe_notice_remaining = 0.0
        self.safe_notice_kind = "fire"
        self.gas = 15.0
        self.temp = 25.0
        self.phase = 0.0

        self.person_state = "cooking"
        self.person_x = PERSON_COOK_X

    def sync_state(
        self,
        *,
        light_on: bool,
        hood_on: bool,
        mist_on: bool,
        buzzer_on: bool,
        window_on: bool,
        window_open_frac: float,
        fire_on: bool,
        flame_scale: float,
        auto_mode: bool,
        auto_spray_delay: float,
        extinguish_remaining: float,
        auto_vent_delay: float,
        gas_vent_remaining: float,
        safe_notice_remaining: float,
        safe_notice_kind: str,
        gas: float,
        temp: float,
        phase: float,
        person_state: str,
        person_x: float,
    ):
        self.light_on = light_on
        self.hood_on = hood_on
        self.mist_on = mist_on
        self.buzzer_on = buzzer_on
        self.window_on = window_on
        self.window_open_frac = window_open_frac
        self.fire_on = fire_on
        self.flame_scale = flame_scale
        self.auto_mode = auto_mode
        self.auto_spray_delay = auto_spray_delay
        self.extinguish_remaining = extinguish_remaining
        self.auto_vent_delay = auto_vent_delay
        self.gas_vent_remaining = gas_vent_remaining
        self.safe_notice_remaining = safe_notice_remaining
        self.safe_notice_kind = safe_notice_kind
        self.gas = gas
        self.temp = temp
        self.phase = phase
        self.person_state = person_state
        self.person_x = person_x
        self.update()

    def _status_info(self) -> tuple[str, QColor]:
        if self.fire_on and self.mist_on and self.extinguish_remaining > 0.0:
            return f"ĐANG DẬP LỬA (còn {self.extinguish_remaining:.1f}s)...", QColor("#0284C7")
        if self.fire_on:
            if self.auto_mode and self.auto_spray_delay > 0.0:
                return f"BÁO CHÁY! Tự phun sau {self.auto_spray_delay:.1f}s...", QColor("#DC2626")
            return "BÁO CHÁY — Hãy bật ON Vòi Nước!", QColor("#DC2626")
        if self.gas_vent_remaining > 0.0:
            return f"ĐANG HÚT GAS & MỞ CỬA (còn {self.gas_vent_remaining:.1f}s)...", QColor("#0D9488")
        if self.safe_notice_remaining > 0.0:
            if self.safe_notice_kind == "gas":
                return "ĐÃ HÚT SẠCH GAS — BẾP AN TOÀN", QColor("#15803D")
            return "ĐÃ DẬP LỬA — BẾP AN TOÀN", QColor("#15803D")
        if self.gas >= 80.0:
            return f"RÒ RỈ GAS ({int(round(self.gas))} ppm) — Bật Hút Mùi & Cửa Sổ!", QColor("#DC2626")
        if self.gas >= GAS_OPEN_THRESHOLD:
            return f"KHÍ GAS CAO ({int(round(self.gas))} ppm) — Bật Hút Mùi & Cửa Sổ!", QColor("#D97706")
        mode_txt = "TỰ ĐỘNG" if self.auto_mode else "THỦ CÔNG"
        return f"HỆ THỐNG AN TOÀN ({mode_txt})", QColor("#15803D")

    def paintEvent(self, event):
        w, h = self.width(), self.height()
        if w < 40 or h < 40:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        card_rect = QRectF(1.0, 1.0, w - 2.0, h - 2.0)
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.setBrush(QColor("#F8FAFC"))
        p.drawRoundedRect(card_rect, 14.0, 14.0)

        if self.use_external and self.external_pix and not self.external_pix.isNull():
            inner = QRectF(10.0, 10.0, w - 20.0, h - 20.0)
            scaled = self.external_pix.scaled(
                int(inner.width()),
                int(inner.height()),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            ox = inner.left() + (inner.width() - scaled.width()) / 2.0
            oy = inner.top() + (inner.height() - scaled.height()) / 2.0
            p.drawPixmap(int(ox), int(oy), scaled)
            self._draw_status_pill(p, 16.0, 16.0)
            p.end()
            return

        scale = min((w - 16.0) / self.VW, (h - 16.0) / self.VH)
        if scale <= 0.1:
            p.end()
            return
        ox = (w - self.VW * scale) / 2.0
        oy = (h - self.VH * scale) / 2.0

        p.save()
        p.translate(ox, oy)
        p.scale(scale, scale)
        self._draw_vector_kitchen(p)
        p.restore()

        self._draw_status_pill(p, 16.0, 16.0)
        p.end()

    def _draw_status_pill(self, p: QPainter, x: float, y: float):
        text, color = self._status_info()
        p.save()
        font = QFont("Segoe UI", 9, QFont.Weight.Bold)
        p.setFont(font)
        fm = p.fontMetrics()
        tw = fm.horizontalAdvance(text)
        pill = QRectF(x, y, tw + 34.0, 28.0)

        p.setPen(QPen(color, 1.4))
        p.setBrush(QColor(255, 255, 255, 240))
        p.drawRoundedRect(pill, 14.0, 14.0)

        dot_alpha = 255
        if self.buzzer_on or self.fire_on:
            dot_alpha = max(90, min(255, int(170 + 85 * math.sin(self.phase * 3.0))))
        dot_c = QColor(color.red(), color.green(), color.blue(), dot_alpha)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(dot_c)
        p.drawEllipse(QPointF(x + 14.0, y + 14.0), 4.5, 4.5)

        p.setPen(color)
        p.drawText(
            QRectF(x + 24.0, y, tw + 6.0, 28.0),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            text,
        )
        p.restore()

    def _draw_vector_kitchen(self, p: QPainter):
        room_clip = QPainterPath()
        room_rect = QRectF(18.0, 24.0, 604.0, 412.0)
        room_clip.addRoundedRect(room_rect, 12.0, 12.0)

        p.save()
        p.setClipPath(room_clip)

        # 1. Tường nền & sàn
        wall_grad = QLinearGradient(0.0, 56.0, 0.0, 354.0)
        wall_grad.setColorAt(0.0, QColor("#F5F2EC"))
        wall_grad.setColorAt(1.0, QColor("#E7E2D9"))
        p.fillRect(QRectF(18.0, 56.0, 604.0, 298.0), wall_grad)

        floor_grad = QLinearGradient(0.0, 354.0, 0.0, 436.0)
        floor_grad.setColorAt(0.0, QColor("#DDD8D0"))
        floor_grad.setColorAt(1.0, QColor("#C6C0B6"))
        p.fillRect(QRectF(18.0, 354.0, 604.0, 82.0), floor_grad)

        p.setPen(QPen(QColor(150, 144, 134, 90), 1.0))
        for gx in range(50, 610, 70):
            top_x = 320.0 + (gx - 320.0) * 0.78
            p.drawLine(QPointF(top_x, 354.0), QPointF(float(gx), 436.0))
        for gy in (376.0, 404.0):
            p.drawLine(QPointF(18.0, gy), QPointF(622.0, gy))

        # 2. Trần thạch cao & đèn âm trần
        ceil_grad = QLinearGradient(0.0, 24.0, 0.0, 62.0)
        ceil_grad.setColorAt(0.0, QColor("#E2E8F0"))
        ceil_grad.setColorAt(1.0, QColor("#CBD5E1"))
        p.fillRect(QRectF(18.0, 24.0, 604.0, 36.0), ceil_grad)
        p.fillRect(QRectF(164.0, 52.0, 336.0, 8.0), QColor("#FDE68A") if self.light_on else QColor("#DCE2EA"))

        if self.light_on:
            for lx in (225.0, 345.0, 465.0):
                cone = QPolygonF([
                    QPointF(lx - 10.0, 60.0),
                    QPointF(lx + 10.0, 60.0),
                    QPointF(lx + 108.0, 360.0),
                    QPointF(lx - 108.0, 360.0),
                ])
                lg = QLinearGradient(lx, 60.0, lx, 340.0)
                lg.setColorAt(0.0, QColor(255, 232, 160, 95))
                lg.setColorAt(0.55, QColor(255, 232, 160, 36))
                lg.setColorAt(1.0, QColor(255, 232, 160, 0))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(lg)
                p.drawPolygon(cone)

        for lx in (225.0, 345.0, 465.0):
            p.setPen(QPen(QColor("#94A3B8"), 1.0))
            p.setBrush(QColor("#FEF08A") if self.light_on else QColor("#F8FAFC"))
            p.drawEllipse(QRectF(lx - 11.0, 52.0, 22.0, 7.0))

        # 3. Cửa sổ trượt thông minh
        self._draw_sliding_window(p, QRectF(498.0, 108.0, 104.0, 134.0))

        # 4. Gạch ốp tường bếp
        bs = QRectF(152.0, 184.0, 336.0, 88.0)
        p.fillRect(bs, QColor("#ECE9E2"))
        p.setPen(QPen(QColor("#DCD6CC"), 1.0))
        for row, ty in enumerate(range(184, 274, 22)):
            p.drawLine(QPointF(bs.left(), float(ty)), QPointF(bs.right(), float(ty)))
            offset = 24 if row % 2 else 0
            for tx in range(int(bs.left()) + offset, int(bs.right()), 48):
                p.drawLine(QPointF(float(tx), float(ty)), QPointF(float(tx), float(min(bs.bottom(), ty + 22))))

        # 5. Tủ lạnh 2 cánh thép đen
        fridge = QRectF(40.0, 108.0, 104.0, 256.0)
        fg = QLinearGradient(fridge.left(), fridge.top(), fridge.right(), fridge.top())
        fg.setColorAt(0.0, QColor("#252B33"))
        fg.setColorAt(0.35, QColor("#3C444F"))
        fg.setColorAt(1.0, QColor("#232830"))
        p.setPen(QPen(QColor("#1E242B"), 1.5))
        p.setBrush(fg)
        p.drawRoundedRect(fridge, 4.0, 4.0)
        p.setPen(QPen(QColor("#181C22"), 2.0))
        p.drawLine(QPointF(fridge.center().x(), fridge.top() + 4.0), QPointF(fridge.center().x(), fridge.bottom() - 4.0))
        p.drawLine(QPointF(fridge.left() + 3.0, 266.0), QPointF(fridge.right() - 3.0, 266.0))
        p.setPen(QPen(QColor("#475569"), 1.0))
        p.setBrush(QColor("#181E24"))
        p.drawRoundedRect(QRectF(52.0, 178.0, 26.0, 46.0), 2.0, 2.0)
        p.setBrush(QColor("#22C55E"))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(65.0, 186.0), 2.2, 2.2)
        p.setBrush(QColor("#94A3B8"))
        p.drawRoundedRect(QRectF(83.0, 174.0, 4.0, 56.0), 2.0, 2.0)
        p.drawRoundedRect(QRectF(97.0, 174.0, 4.0, 56.0), 2.0, 2.0)
        p.drawRoundedRect(QRectF(72.0, 282.0, 40.0, 4.0), 2.0, 2.0)

        # 6. Tủ bếp trên
        for cab_rect, split in [(QRectF(156.0, 90.0, 130.0, 92.0), True), (QRectF(406.0, 90.0, 78.0, 92.0), False)]:
            p.setPen(QPen(QColor("#CFC5B7"), 1.3))
            p.setBrush(QColor("#EBE4D8"))
            p.drawRect(cab_rect)
            p.fillRect(QRectF(cab_rect.left(), cab_rect.bottom() - 6.0, cab_rect.width(), 6.0), QColor("#B8936C"))
            if split:
                mid = cab_rect.center().x()
                p.setPen(QPen(QColor("#CFC5B7"), 1.2))
                p.drawLine(QPointF(mid, cab_rect.top()), QPointF(mid, cab_rect.bottom() - 6.0))
                p.fillRect(QRectF(mid - 9.0, cab_rect.bottom() - 36.0, 3.0, 20.0), QColor("#475569"))
                p.fillRect(QRectF(mid + 6.0, cab_rect.bottom() - 36.0, 3.0, 20.0), QColor("#475569"))
            else:
                p.fillRect(QRectF(cab_rect.left() + 8.0, cab_rect.bottom() - 36.0, 3.0, 20.0), QColor("#475569"))

        if self.light_on:
            p.fillRect(QRectF(162.0, 182.0, 118.0, 4.0), QColor("#FEF08A"))
            ug = QLinearGradient(0.0, 186.0, 0.0, 250.0)
            ug.setColorAt(0.0, QColor(254, 240, 138, 85))
            ug.setColorAt(1.0, QColor(254, 240, 138, 0))
            p.fillRect(QRectF(156.0, 186.0, 130.0, 64.0), ug)

        # 7. Tủ bếp dưới, mặt đá & lò nướng
        p.setPen(Qt.PenStyle.NoPen)
        p.fillRect(QRectF(152.0, 268.0, 456.0, 12.0), QColor("#2D333B"))
        p.fillRect(QRectF(152.0, 268.0, 456.0, 2.5), QColor("#5B6573"))

        p.setPen(QPen(QColor("#CFC5B7"), 1.2))
        p.setBrush(QColor("#E9E2D6"))
        p.drawRect(QRectF(156.0, 280.0, 448.0, 82.0))
        p.setPen(Qt.PenStyle.NoPen)
        p.fillRect(QRectF(156.0, 362.0, 448.0, 12.0), QColor("#A68462"))

        p.setPen(QPen(QColor("#CFC5B7"), 1.2))
        for vx in (224.0, 290.0, 404.0, 488.0, 546.0):
            p.drawLine(QPointF(vx, 280.0), QPointF(vx, 362.0))
        p.setPen(Qt.PenStyle.NoPen)
        for hx in (176.0, 244.0, 434.0, 512.0, 562.0):
            p.fillRect(QRectF(hx, 294.0, 22.0, 3.0), QColor("#475569"))

        oven = QRectF(296.0, 284.0, 102.0, 72.0)
        p.setPen(QPen(QColor("#475569"), 1.2))
        p.setBrush(QColor("#1E242B"))
        p.drawRoundedRect(oven, 3.0, 3.0)
        glass_o = QRectF(307.0, 304.0, 80.0, 42.0)
        p.setBrush(QColor("#7C2D12") if self.fire_on else QColor("#334155"))
        p.drawRoundedRect(glass_o, 2.0, 2.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#CBD5E1"))
        p.drawRoundedRect(QRectF(314.0, 298.0, 66.0, 3.5), 1.5, 1.5)
        for kx in (322.0, 347.0, 372.0):
            p.drawEllipse(QPointF(kx, 291.0), 3.0, 3.0)

        # Bồn rửa inox & vòi nước
        p.setPen(Qt.PenStyle.NoPen)
        p.fillRect(QRectF(518.0, 265.0, 62.0, 4.0), QColor("#94A3B8"))
        p.setPen(QPen(QColor("#64748B"), 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.setBrush(Qt.BrushStyle.NoBrush)
        faucet = QPainterPath()
        faucet.moveTo(549.0, 266.0)
        faucet.lineTo(549.0, 236.0)
        faucet.cubicTo(549.0, 222.0, 532.0, 222.0, 532.0, 238.0)
        p.drawPath(faucet)

        p.setPen(QPen(QColor("#64748B"), 1.0))
        p.setBrush(QColor("#CBD5E1"))
        p.drawRoundedRect(QRectF(428.0, 246.0, 32.0, 22.0), 3.0, 3.0)
        p.setBrush(QColor("#334155"))
        p.drawRoundedRect(QRectF(432.0, 241.0, 24.0, 5.0), 2.0, 2.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#D97706"))
        p.drawRoundedRect(QRectF(472.0, 244.0, 12.0, 24.0), 2.0, 2.0)

        # 8. Máy hút mùi
        chimney = QRectF(324.0, 60.0, 46.0, 92.0)
        cg = QLinearGradient(chimney.left(), 0.0, chimney.right(), 0.0)
        cg.setColorAt(0.0, QColor("#252B33"))
        cg.setColorAt(0.4, QColor("#4A5563"))
        cg.setColorAt(1.0, QColor("#1F242B"))
        p.fillRect(chimney, cg)

        hood_poly = QPolygonF([
            QPointF(324.0, 152.0),
            QPointF(370.0, 152.0),
            QPointF(404.0, 184.0),
            QPointF(290.0, 184.0),
        ])
        p.setPen(QPen(QColor("#1E242B"), 1.2))
        p.setBrush(cg)
        p.drawPolygon(hood_poly)
        p.fillRect(QRectF(290.0, 182.0, 114.0, 8.0), QColor("#181C22"))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#2DD4BF") if self.hood_on else QColor("#475569"))
        p.drawEllipse(QPointF(386.0, 186.0), 3.0, 3.0)
        if self.hood_on:
            p.setBrush(QColor(45, 212, 191, 65))
            p.drawEllipse(QPointF(386.0, 186.0), 7.0, 7.0)

        # 9. Mặt bếp gas & nồi nấu đang đặt trên bếp trái
        p.setPen(Qt.PenStyle.NoPen)
        p.fillRect(QRectF(298.0, 261.0, 98.0, 7.0), QColor("#111827"))
        p.setPen(QPen(QColor("#6B7280"), 2.0))
        for bx in (322.0, 372.0):
            p.drawLine(QPointF(bx - 14.0, 259.0), QPointF(bx + 14.0, 259.0))
            p.drawLine(QPointF(bx - 10.0, 259.0), QPointF(bx - 10.0, 262.0))
            p.drawLine(QPointF(bx + 10.0, 259.0), QPointF(bx + 10.0, 262.0))

        # Nồi inox đang nấu trên kiềng trái
        p.setPen(QPen(QColor("#475569"), 1.2))
        p.setBrush(QColor("#94A3B8"))
        p.drawRoundedRect(QRectF(307.0, 245.0, 32.0, 14.0), 2.5, 2.5)
        p.setPen(QPen(QColor("#334155"), 2.0))
        p.drawLine(QPointF(303.0, 249.0), QPointF(307.0, 249.0))
        p.drawLine(QPointF(339.0, 249.0), QPointF(343.0, 249.0))

        if not self.fire_on and self.gas < GAS_OPEN_THRESHOLD:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(56, 189, 248, 210))
            for ox in (-7.0, 0.0, 7.0):
                p.drawEllipse(QPointF(323.0 + ox, 259.5), 2.6, 2.0)
            p.setPen(QPen(QColor(255, 255, 255, 160), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(3):
                sw = math.sin(self.phase * 2.5 + i * 2.0) * 3.0
                sx = 315.0 + i * 8.0
                st_path = QPainterPath()
                st_path.moveTo(sx, 241.0)
                st_path.cubicTo(sx - sw, 232.0, sx + sw, 224.0, sx, 216.0)
                p.drawPath(st_path)

        # 10. Cảm biến gas MQ-2 & thiết bị trần
        self._draw_wall_gas_sensor(p, QRectF(162.0, 187.0, 104.0, 48.0))
        self._draw_ceiling_alarm(p, 286.0, 60.0)
        self._draw_ceiling_sprinkler(p, 418.0, 60.0)

        # 11. Luồng hút mùi
        if self.hood_on:
            pen_hood = QPen(QColor(20, 184, 166, 205), 2.2, Qt.PenStyle.DashLine)
            pen_hood.setDashOffset((self.phase * 14.0) % 24.0)
            p.setPen(pen_hood)
            for dx in (-26.0, 0.0, 26.0):
                flow = QPainterPath()
                flow.moveTo(347.0 + dx * 1.15, 252.0)
                flow.cubicTo(
                    347.0 + dx * 0.9, 232.0,
                    347.0 + dx * 0.55, 212.0,
                    347.0 + dx * 0.45, 192.0,
                )
                p.drawPath(flow)

        # 12. Làn khí gas rò rỉ
        if self.gas >= 28.0:
            intensity = min(1.0, (self.gas - 25.0) / 85.0)
            gas_rgb = (234, 88, 12) if self.gas >= 80.0 else (148, 163, 184)
            p.setPen(Qt.PenStyle.NoPen)
            for i in range(10):
                t = ((i / 10.0) + self.phase * 0.16) % 1.0
                if self.window_open_frac > 0.3 and i % 2 == 0:
                    cx = 360.0 + t * 195.0
                    cy = 248.0 - t * 88.0 + math.sin(self.phase * 2.0 + i) * 8.0
                elif self.hood_on and i % 3 == 0:
                    cx = 347.0 + math.sin(self.phase * 2.5 + i) * 14.0 * (1.0 - t)
                    cy = 250.0 - t * 66.0
                else:
                    cx = 344.0 - t * 102.0 + math.sin(self.phase * 2.0 + i * 1.3) * 14.0
                    cy = 252.0 - t * 34.0 - math.cos(self.phase + i) * 6.0
                r = 9.0 + t * 20.0
                alpha = max(0, min(145, int(115 * intensity * (1.0 - t * 0.72))))
                p.setBrush(QColor(gas_rgb[0], gas_rgb[1], gas_rgb[2], alpha))
                p.drawEllipse(QPointF(cx, cy), r, r * 0.65)

        # 13. Lửa cháy trên bếp
        if self.fire_on:
            fs = max(0.12, min(1.0, self.flame_scale))
            glow = QRadialGradient(347.0, 238.0, 92.0 * fs + 18.0)
            glow.setColorAt(0.0, QColor(255, 130, 30, int(145 * fs)))
            glow.setColorAt(0.6, QColor(255, 80, 20, int(45 * fs)))
            glow.setColorAt(1.0, QColor(255, 80, 20, 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(glow)
            p.drawEllipse(QPointF(347.0, 238.0), 92.0 * fs + 18.0, 92.0 * fs + 18.0)

            for idx, fx in enumerate((322.0, 347.0, 372.0)):
                base_h = (56.0 if idx == 1 else 40.0) * fs
                flick = math.sin(self.phase * 6.0 + idx * 2.1) * (6.5 * fs)
                self._draw_flame(p, fx, 258.0, (17.0 if idx == 1 else 13.0) * (0.55 + 0.45 * fs), base_h + flick)

        # 14. Vòi phun nước từ trần
        if self.mist_on:
            nz_x, nz_y = 418.0, 82.0
            cone = QPolygonF([
                QPointF(nz_x - 4.0, nz_y),
                QPointF(nz_x + 4.0, nz_y),
                QPointF(424.0, 268.0),
                QPointF(282.0, 268.0),
            ])
            mg = QLinearGradient(nz_x, nz_y, 355.0, 268.0)
            mg.setColorAt(0.0, QColor(56, 189, 248, 125))
            mg.setColorAt(0.7, QColor(125, 211, 252, 55))
            mg.setColorAt(1.0, QColor(186, 230, 253, 18))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(mg)
            p.drawPolygon(cone)

            p.setPen(QPen(QColor(224, 242, 254, 225), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(28):
                t = ((i / 28.0) + self.phase * 0.55) % 1.0
                spread = ((i * 37) % 100) / 100.0
                tx = 286.0 + spread * 136.0
                px1 = nz_x + (tx - nz_x) * t
                py1 = nz_y + (268.0 - nz_y) * t
                t2 = min(1.0, t + 0.08)
                px2 = nz_x + (tx - nz_x) * t2
                py2 = nz_y + (268.0 - nz_y) * t2
                p.drawLine(QPointF(px1, py1), QPointF(px2, py2))

            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(125, 211, 252, 130))
            p.drawEllipse(QRectF(286.0, 265.0, 122.0, 6.0))

            if self.fire_on:
                for i in range(7):
                    st = ((i / 7.0) + self.phase * 0.28) % 1.0
                    sx = 310.0 + (i % 4) * 20.0 + math.sin(self.phase * 2.0 + i) * 8.0
                    sy = 248.0 - st * 58.0
                    sr = 10.0 + st * 15.0
                    sa = max(0, min(145, int(115 * (1.0 - st))))
                    p.setBrush(QColor(255, 255, 255, sa))
                    p.drawEllipse(QPointF(sx, sy), sr, sr * 0.72)

        # 15. Nhân vật nữ trong bếp
        if self.person_state == "safe_outside":
            self._draw_evacuated_badge(p)
        else:
            self._draw_person(p, self.person_x, PERSON_FOOT_Y)

        # 16. Đường tín hiệu trần nối về bảng điều khiển bên phải
        line_c = QColor("#DC2626") if (self.fire_on or self.gas >= 80.0) else (
            QColor("#D97706") if self.gas >= GAS_OPEN_THRESHOLD else QColor("#0D9488")
        )
        p.setPen(QPen(line_c, 1.5, Qt.PenStyle.DotLine))
        p.drawLine(QPointF(424.0, 72.0), QPointF(620.0, 72.0))
        p.setBrush(line_c)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(616.0, 72.0), 3.0, 3.0)

        p.restore()

        p.setPen(QPen(QColor("#CBD5E1"), 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(room_rect, 12.0, 12.0)

    def _draw_evacuated_badge(self, p: QPainter):
        p.save()
        text = "← Cô ấy đã chạy ra ngoài an toàn"
        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        p.setFont(font)
        tw = p.fontMetrics().horizontalAdvance(text)
        box = QRectF(28.0, 384.0, tw + 22.0, 26.0)
        p.setPen(QPen(QColor("#15803D"), 1.5))
        p.setBrush(QColor(255, 255, 255, 238))
        p.drawRoundedRect(box, 13.0, 13.0)
        p.setPen(QColor("#15803D"))
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, text)
        p.restore()

    def _draw_speech_bubble(
        self,
        p: QPainter,
        target_x: float,
        target_y: float,
        text: str,
        border_color: QColor,
        text_color: QColor,
    ):
        p.save()
        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        p.setFont(font)
        tw = p.fontMetrics().horizontalAdvance(text)
        bw = tw + 22.0
        bh = 26.0
        bx = max(26.0, min(614.0 - bw, target_x - bw * 0.72))
        by = 148.0 if target_y < 290.0 else 156.0
        rect = QRectF(bx, by, bw, bh)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 30))
        p.drawRoundedRect(rect.translated(1.5, 2.0), 10.0, 10.0)

        p.setPen(QPen(border_color, 1.8))
        p.setBrush(QColor(255, 255, 255, 248))
        p.drawRoundedRect(rect, 10.0, 10.0)

        tail_root_x = max(bx + 14.0, min(bx + bw - 14.0, target_x - 10.0))
        tip_x = max(32.0, min(608.0, target_x - 4.0))
        tip_y = max(rect.bottom() + 8.0, min(target_y - 12.0, rect.bottom() + 50.0))
        if 156.0 <= tip_x <= 272.0:
            tip_y = min(tip_y, 184.0)

        tail = QPolygonF([
            QPointF(tail_root_x - 5.5, rect.bottom() - 1.0),
            QPointF(tail_root_x + 5.5, rect.bottom() - 1.0),
            QPointF(tip_x, tip_y),
        ])
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 248))
        p.drawPolygon(tail)
        p.setPen(QPen(border_color, 1.6))
        p.drawLine(QPointF(tail_root_x - 5.5, rect.bottom()), QPointF(tip_x, tip_y))
        p.drawLine(QPointF(tail_root_x + 5.5, rect.bottom()), QPointF(tip_x, tip_y))

        p.setPen(text_color)
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
        p.restore()

    def _draw_person(self, p: QPainter, x: float, foot_y: float):
        """Vẽ nhân vật nữ dễ thương: tóc nâu đuôi ngựa buộc nơ hồng, mắt mi cong, áo hồng tay phồng, váy xếp ly & tạp dề viền bèo."""
        st = self.person_state
        ph = self.phase

        outline = QColor("#3B2830")
        skin_light = QColor("#FFE5D0")
        skin_mid = QColor("#F5C7A4")
        hair_dark = QColor("#4E2B1E")
        hair_mid = QColor("#74412D")
        hair_hi = QColor("#B27456")
        blouse_top = QColor("#F2889E")
        blouse_bot = QColor("#DC6680")
        skirt_col = QColor("#334A6B")
        apron_col = QColor("#FFFFFF")
        apron_shade = QColor("#E2E8F0")
        ribbon_col = QColor("#F43F5E")
        ribbon_hi = QColor("#FB7185")
        shoe_col = QColor("#8F384C")
        sock_col = QColor("#FFF8F5")

        facing = -1.0 if st == "panic_run" else 1.0
        tilt_deg = 0.0
        bob = 0.0
        shake_x = 0.0
        left_leg_deg = 0.0
        right_leg_deg = 0.0

        if st == "cooking":
            bob = math.sin(ph * 1.4) * 1.1
        elif st == "gas_cough":
            tilt_deg = -6.0
            shake_x = math.sin(ph * 18.0) * 1.2
            bob = abs(math.sin(ph * 4.5)) * 1.5
            left_leg_deg = -7.0
            right_leg_deg = 7.0
        elif st == "panic_shock":
            bob = -7.0 + abs(math.sin(ph * 14.0)) * 2.5
            shake_x = math.sin(ph * 26.0) * 2.0
            left_leg_deg = -12.0
            right_leg_deg = 12.0
        elif st == "panic_run":
            stride = math.sin(ph * 14.0)
            left_leg_deg = stride * 32.0
            right_leg_deg = -stride * 32.0
            bob = -abs(stride) * 7.0
            tilt_deg = -15.0
        elif st == "returning":
            stride = math.sin(ph * 6.5)
            left_leg_deg = stride * 18.0
            right_leg_deg = -stride * 18.0
            bob = -abs(stride) * 3.0

        px = x + shake_x
        hip_y = foot_y - 68.0 + bob

        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(35, 25, 35, 42))
        p.drawEllipse(QRectF(px - 22.0, foot_y - 4.0, 44.0, 9.0))

        if st == "panic_run":
            p.setBrush(QColor(226, 232, 240, 185))
            for i in range(3):
                dt = ((i / 3.0) + ph * 0.9) % 1.0
                dx = px + 18.0 + dt * 34.0
                dy = foot_y - 4.0 - dt * 10.0
                dr = 4.0 + dt * 7.0
                p.drawEllipse(QPointF(dx, dy), dr, dr * 0.7)

        p.translate(px, hip_y)

        def draw_leg(angle_deg: float, offset_x: float, shade_factor: int):
            p.save()
            p.translate(offset_x, 2.0)
            p.rotate(angle_deg)
            leg_c = skin_mid.darker(shade_factor)
            p.setPen(QPen(outline, 1.2))
            p.setBrush(leg_c)
            leg_path = QPainterPath()
            leg_path.moveTo(-4.8, 0.0)
            leg_path.lineTo(4.8, 0.0)
            leg_path.lineTo(3.8, 52.0)
            leg_path.lineTo(-3.8, 52.0)
            leg_path.closeSubpath()
            p.drawPath(leg_path)

            p.setBrush(sock_col)
            p.drawRoundedRect(QRectF(-4.2, 46.0, 8.4, 13.0), 2.0, 2.0)

            sc = shoe_col.darker(shade_factor)
            p.setBrush(sc)
            shoe_x = -5.5 if facing > 0 else -11.5
            p.drawRoundedRect(QRectF(shoe_x, 55.5, 17.0, 9.0), 4.5, 4.5)
            p.setPen(QPen(sc.darker(115), 1.3))
            strap_x = 1.0 if facing > 0 else -1.0
            p.drawLine(QPointF(strap_x, 55.8), QPointF(strap_x, 60.0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 95))
            shine_x = 3.0 if facing > 0 else -8.0
            p.drawEllipse(QPointF(shine_x, 58.2), 3.0, 1.2)
            p.restore()

        draw_leg(left_leg_deg, -6.0, 108)
        draw_leg(right_leg_deg, 6.0, 100)

        p.rotate(tilt_deg)

        def draw_girl_arm(
            sx: float,
            sy: float,
            ex: float,
            ey: float,
            hx: float,
            hy: float,
            sleeve_c: QColor,
        ):
            p.setPen(QPen(outline, 8.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawLine(QPointF(sx, sy), QPointF(ex, ey))
            p.drawLine(QPointF(ex, ey), QPointF(hx, hy))
            p.setPen(QPen(skin_mid, 5.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawLine(QPointF(sx, sy), QPointF(ex, ey))
            p.drawLine(QPointF(ex, ey), QPointF(hx, hy))

            p.setPen(QPen(outline, 1.2))
            p.setBrush(sleeve_c)
            p.drawEllipse(QPointF(sx + (ex - sx) * 0.2, sy + (ey - sy) * 0.2), 7.2, 6.6)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 70))
            p.drawEllipse(QPointF(sx + (ex - sx) * 0.14 - 1.5, sy + (ey - sy) * 0.14 - 2.0), 3.0, 2.0)

            p.setPen(QPen(outline, 1.1))
            p.setBrush(skin_light)
            p.drawEllipse(QPointF(hx, hy), 4.3, 4.1)

        head_cx, head_cy = facing * 1.2, -68.5
        if st == "cooking":
            tail_sway = math.sin(ph * 1.8) * 3.5
            tail_lift = 0.0
        elif st == "gas_cough":
            tail_sway = math.sin(ph * 11.0) * 5.0
            tail_lift = -5.0
        elif st == "panic_shock":
            tail_sway = math.sin(ph * 18.0) * 4.0
            tail_lift = -10.0
        elif st == "panic_run":
            tail_sway = math.sin(ph * 14.0) * 8.0
            tail_lift = -14.0
        else:
            tail_sway = math.sin(ph * 6.5) * 4.5
            tail_lift = -3.0

        tie_x = head_cx - facing * 13.5
        tie_y = head_cy - 6.0
        p.save()
        ptail = QPainterPath()
        ptail.moveTo(tie_x, tie_y - 3.5)
        if st == "panic_run":
            ptail.cubicTo(
                tie_x - facing * 16.0, tie_y - 11.0 + tail_sway * 0.3,
                tie_x - facing * 30.0, tie_y - 4.0 + tail_sway,
                tie_x - facing * 34.0, tie_y + 10.0 + tail_sway,
            )
            ptail.cubicTo(
                tie_x - facing * 22.0, tie_y + 14.0 + tail_sway * 0.6,
                tie_x - facing * 11.0, tie_y + 8.0,
                tie_x, tie_y + 3.5,
            )
        else:
            ptail.cubicTo(
                tie_x - facing * 16.0, tie_y - 2.0 + tail_lift * 0.4,
                tie_x - facing * 18.0 + tail_sway, tie_y + 19.0 + tail_lift,
                tie_x - facing * 10.0 + tail_sway, tie_y + 34.0 + tail_lift,
            )
            ptail.cubicTo(
                tie_x - facing * 2.0 + tail_sway * 0.5, tie_y + 24.0 + tail_lift * 0.7,
                tie_x - facing * 2.0, tie_y + 10.0,
                tie_x, tie_y + 3.5,
            )
        ptail.closeSubpath()
        hgrad = QLinearGradient(tie_x, tie_y - 8.0, tie_x - facing * 24.0, tie_y + 30.0)
        hgrad.setColorAt(0.0, hair_mid)
        hgrad.setColorAt(0.55, hair_dark)
        hgrad.setColorAt(1.0, hair_mid)
        p.setPen(QPen(outline, 1.2))
        p.setBrush(hgrad)
        p.drawPath(ptail)

        p.setPen(QPen(outline, 1.0))
        p.setBrush(ribbon_col)
        bow_l = QPolygonF([
            QPointF(tie_x, tie_y),
            QPointF(tie_x - 8.5, tie_y - 6.0),
            QPointF(tie_x - 6.5, tie_y + 4.5),
        ])
        bow_r = QPolygonF([
            QPointF(tie_x, tie_y),
            QPointF(tie_x + 7.5, tie_y - 5.5),
            QPointF(tie_x + 5.5, tie_y + 4.0),
        ])
        p.drawPolygon(bow_l)
        p.drawPolygon(bow_r)
        p.setPen(QPen(ribbon_hi, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(QPointF(tie_x, tie_y + 1.0), QPointF(tie_x - facing * 4.5, tie_y + 10.0 + tail_sway * 0.25))
        p.drawLine(QPointF(tie_x, tie_y + 1.0), QPointF(tie_x - facing * 1.5, tie_y + 11.0 + tail_sway * 0.2))
        p.setPen(QPen(outline, 0.9))
        p.setBrush(ribbon_hi)
        p.drawEllipse(QPointF(tie_x, tie_y), 3.0, 3.0)
        p.restore()

        p.setPen(QPen(outline, 1.1))
        p.setBrush(hair_dark)
        back_hair = QPainterPath()
        back_hair.moveTo(head_cx - facing * 14.0, head_cy + 1.0)
        back_hair.cubicTo(
            head_cx - facing * 17.0, head_cy + 18.0,
            head_cx - facing * 8.0, head_cy + 27.0,
            head_cx, head_cy + 18.0,
        )
        back_hair.cubicTo(
            head_cx + facing * 10.0, head_cy + 20.0,
            head_cx + facing * 14.0, head_cy + 10.0,
            head_cx + facing * 13.0, head_cy - 1.0,
        )
        back_hair.closeSubpath()
        p.drawPath(back_hair)

        if st == "cooking":
            draw_girl_arm(-9.0, -39.0, -15.0, -21.0, -10.0, -5.0, blouse_bot.darker(108))
        elif st == "gas_cough":
            wave = math.sin(ph * 11.0) * 10.0
            draw_girl_arm(10.0, -39.0, 26.0, -47.0 + wave * 0.45, 42.0 + wave * 0.3, -65.0 + wave, blouse_bot.darker(108))
        elif st == "panic_shock":
            draw_girl_arm(-10.0, -39.0, -24.0, -58.0, -21.0, -84.0, blouse_bot.darker(108))
        elif st == "panic_run":
            swing = math.sin(ph * 14.0) * 14.0
            draw_girl_arm(-8.0, -39.0, -24.0, -55.0 + swing * 0.4, -34.0, -76.0 + swing, blouse_bot.darker(108))
        elif st == "returning":
            sw = math.sin(ph * 6.5) * 8.5
            draw_girl_arm(-9.0, -39.0, -13.0 - sw * 0.3, -21.0, -11.0 - sw, -4.0, blouse_bot.darker(108))

        flare_back = -facing * 7.5 if st == "panic_run" else -facing * 1.5
        skirt_path = QPainterPath()
        skirt_path.moveTo(-11.0, -13.0)
        skirt_path.lineTo(11.0, -13.0)
        skirt_path.lineTo(22.0 + flare_back, 19.0)
        skirt_path.quadTo(flare_back * 0.6, 23.0, -22.0 + flare_back, 19.0)
        skirt_path.closeSubpath()
        p.setPen(QPen(outline, 1.2))
        p.setBrush(skirt_col)
        p.drawPath(skirt_path)
        p.setPen(QPen(skirt_col.darker(128), 1.1))
        for lx in (-10.0, -3.5, 3.5, 10.0):
            p.drawLine(QPointF(lx * 0.72, -11.0), QPointF(lx * 1.55 + flare_back * 0.7, 19.0))

        blouse_grad = QLinearGradient(0.0, -45.0, 0.0, -11.0)
        blouse_grad.setColorAt(0.0, blouse_top)
        blouse_grad.setColorAt(1.0, blouse_bot)
        torso = QPainterPath()
        torso.moveTo(-12.5, -43.0)
        torso.cubicTo(-14.0, -32.0, -11.0, -20.0, -11.0, -12.0)
        torso.lineTo(11.0, -12.0)
        torso.cubicTo(11.0, -20.0, 14.0, -32.0, 12.5, -43.0)
        torso.quadTo(0.0, -47.0, -12.5, -43.0)
        p.setPen(QPen(outline, 1.2))
        p.setBrush(blouse_grad)
        p.drawPath(torso)

        p.setPen(QPen(outline, 0.9))
        p.setBrush(apron_col)
        p.drawEllipse(QRectF(-9.5, -46.5, 9.5, 6.0))
        p.drawEllipse(QRectF(0.0, -46.5, 9.5, 6.0))

        p.setPen(QPen(QColor("#CBD5E1"), 2.4))
        p.drawLine(QPointF(-7.5, -43.0), QPointF(-7.5, -31.0))
        p.drawLine(QPointF(7.5, -43.0), QPointF(7.5, -31.0))
        p.setPen(QPen(outline, 1.0))
        p.setBrush(apron_col)
        p.drawRoundedRect(QRectF(-9.0, -33.0, 18.0, 20.0), 3.0, 3.0)

        apron_bot = QPainterPath()
        apron_bot.moveTo(-11.5, -13.0)
        apron_bot.lineTo(11.5, -13.0)
        apron_bot.lineTo(16.5 + flare_back * 0.75, 11.0)
        ap_y = 11.0
        for i in range(4):
            rx1 = (16.5 - (i + 1) * 8.25) + flare_back * 0.75
            mid_x = rx1 + 4.125
            apron_bot.quadTo(mid_x, ap_y + 3.8, rx1, ap_y)
        apron_bot.closeSubpath()
        p.drawPath(apron_bot)

        p.setBrush(ribbon_hi)
        p.setPen(QPen(outline, 0.9))
        p.drawRoundedRect(QRectF(-12.0, -15.0, 24.0, 4.2), 2.0, 2.0)

        p.setPen(QPen(apron_shade.darker(115), 1.0))
        p.setBrush(QColor("#FFF8FA"))
        p.drawRoundedRect(QRectF(-6.0, -6.5, 12.0, 10.0), 2.5, 2.5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(blouse_top)
        p.drawEllipse(QPointF(-1.5, -2.0), 1.8, 1.8)
        p.drawEllipse(QPointF(1.5, -2.0), 1.8, 1.8)
        heart_tip = QPolygonF([QPointF(-3.2, -1.3), QPointF(3.2, -1.3), QPointF(0.0, 2.2)])
        p.drawPolygon(heart_tip)

        p.setPen(QPen(outline, 1.0))
        p.setBrush(skin_mid)
        p.drawRect(QRectF(-4.0, -54.0, 8.0, 10.0))

        ear_x = head_cx - facing * 14.8
        p.setPen(QPen(outline, 1.0))
        p.setBrush(skin_mid)
        p.drawEllipse(QPointF(ear_x, head_cy + 1.5), 3.2, 4.2)
        p.setPen(QPen(QColor("#D97706"), 0.7))
        p.setBrush(QColor("#FEF9C3"))
        p.drawEllipse(QPointF(ear_x, head_cy + 5.0), 2.2, 2.2)

        face_grad = QRadialGradient(head_cx + facing * 3.0, head_cy - 4.0, 18.0)
        face_grad.setColorAt(0.0, skin_light)
        face_grad.setColorAt(1.0, skin_mid)
        head_path = QPainterPath()
        head_path.moveTo(head_cx - 15.2, head_cy - 2.0)
        head_path.cubicTo(head_cx - 15.8, head_cy - 18.0, head_cx + 15.8, head_cy - 18.0, head_cx + 15.2, head_cy - 2.0)
        head_path.cubicTo(head_cx + 14.5, head_cy + 12.0, head_cx + 5.0, head_cy + 17.0, head_cx + facing * 0.8, head_cy + 17.0)
        head_path.cubicTo(head_cx - 5.0, head_cy + 17.0, head_cx - 14.5, head_cy + 12.0, head_cx - 15.2, head_cy - 2.0)
        p.setPen(QPen(outline, 1.25))
        p.setBrush(face_grad)
        p.drawPath(head_path)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(244, 63, 94, 68))
        p.drawEllipse(QPointF(head_cx + (0.0 if facing > 0 else -10.5), head_cy + 4.8), 3.6, 2.1)
        p.drawEllipse(QPointF(head_cx + (11.0 if facing > 0 else -0.2), head_cy + 4.8), 3.1, 1.9)

        eye_x1 = head_cx + (1.2 if facing > 0 else -10.0)
        eye_x2 = head_cx + (10.0 if facing > 0 else -1.2)
        eye_y = head_cy - 0.5

        def draw_pretty_eye(ex: float, ey: float, scared: bool = False):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#FFFFFF"))
            ry = 4.6 if scared else 4.0
            rx = 3.5 if scared else 3.2
            p.drawEllipse(QPointF(ex, ey), rx, ry)
            ig = QLinearGradient(ex, ey - 3.0, ex, ey + 3.5)
            ig.setColorAt(0.0, QColor("#2D1810"))
            ig.setColorAt(1.0, QColor("#8A4E33"))
            p.setBrush(ig)
            irx = 1.6 if scared else 2.5
            iry = 2.0 if scared else 3.1
            p.drawEllipse(QPointF(ex + facing * 0.7, ey + 0.3), irx, iry)
            p.setBrush(QColor("#FFFFFF"))
            p.drawEllipse(QPointF(ex + facing * 0.2 - 0.6, ey - 1.1), 1.1, 1.2)
            p.drawEllipse(QPointF(ex + facing * 0.9, ey + 1.4), 0.55, 0.55)
            p.setPen(QPen(outline, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            lash = QPainterPath()
            lash.moveTo(ex - rx - 0.4, ey - 1.2)
            lash.quadTo(ex, ey - ry - 1.1, ex + rx + 0.4, ey - 1.2)
            p.drawPath(lash)
            p.setPen(QPen(outline, 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            wing = 1.0 if ex > head_cx else -1.0
            p.drawLine(QPointF(ex + wing * rx, ey - 1.8), QPointF(ex + wing * (rx + 1.9), ey - 3.2))

        if st in ("cooking", "returning"):
            p.setPen(QPen(hair_dark, 1.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(eye_x1 - 2.6, eye_y - 6.8), QPointF(eye_x1 + 2.5, eye_y - 7.3))
            p.drawLine(QPointF(eye_x2 - 2.4, eye_y - 7.3), QPointF(eye_x2 + 2.4, eye_y - 6.6))
            draw_pretty_eye(eye_x1, eye_y, scared=False)
            draw_pretty_eye(eye_x2, eye_y, scared=False)
            p.setPen(QPen(QColor("#D99B78"), 1.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawPoint(QPointF(head_cx + facing * 6.0, head_cy + 3.8))
            p.setPen(QPen(QColor("#BE123C"), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            mx = head_cx + facing * 5.2
            smile = QPainterPath()
            smile.moveTo(mx - 3.6, head_cy + 7.5)
            smile.quadTo(mx, head_cy + 11.2, mx + 3.8, head_cy + 7.5)
            p.drawPath(smile)
        elif st == "gas_cough":
            p.setPen(QPen(hair_dark, 1.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(eye_x1 - 2.8, eye_y - 5.5), QPointF(eye_x1 + 2.2, eye_y - 3.8))
            p.drawLine(QPointF(eye_x2 - 2.2, eye_y - 3.8), QPointF(eye_x2 + 2.8, eye_y - 5.5))
            p.setPen(QPen(outline, 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(eye_x1 - 2.5, eye_y - 1.2), QPointF(eye_x1 + 2.2, eye_y + 1.0))
            p.drawLine(QPointF(eye_x1 + 2.2, eye_y + 1.0), QPointF(eye_x1 - 2.2, eye_y + 2.4))
            p.drawLine(QPointF(eye_x2 + 2.5, eye_y - 1.2), QPointF(eye_x2 - 2.2, eye_y + 1.0))
            p.drawLine(QPointF(eye_x2 - 2.2, eye_y + 1.0), QPointF(eye_x2 + 2.2, eye_y + 2.4))
            p.setPen(QPen(outline, 1.0))
            p.setBrush(QColor("#9F1239"))
            p.drawEllipse(QPointF(head_cx + 6.0, head_cy + 8.5), 3.6, 4.0)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#38BDF8"))
            p.drawEllipse(QPointF(head_cx - 10.2, head_cy - 5.0), 2.1, 3.6)
        else:
            p.setPen(QPen(hair_dark, 1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(eye_x1 - 2.8, eye_y - 8.5), QPointF(eye_x1 + 2.4, eye_y - 9.8))
            p.drawLine(QPointF(eye_x2 - 2.4, eye_y - 9.8), QPointF(eye_x2 + 2.8, eye_y - 8.5))
            draw_pretty_eye(eye_x1, eye_y, scared=True)
            draw_pretty_eye(eye_x2, eye_y, scared=True)
            p.setPen(QPen(outline, 1.1))
            p.setBrush(QColor("#BE123C"))
            mx = head_cx + facing * 5.8
            p.drawEllipse(QPointF(mx, head_cy + 8.2), 4.2, 5.2)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#38BDF8"))
            sw_off = (ph * 6.0) % 10.0
            p.drawEllipse(QPointF(head_cx - facing * (15.5 + sw_off * 0.6), head_cy - 7.0), 2.2, 3.5)

        front_hair = QPainterPath()
        if facing > 0:
            front_hair.moveTo(head_cx - 15.8, head_cy + 2.0)
            front_hair.cubicTo(head_cx - 19.5, head_cy - 19.5, head_cx + 12.0, head_cy - 23.0, head_cx + 16.5, head_cy - 4.5)
            front_hair.cubicTo(head_cx + 10.0, head_cy - 9.5, head_cx + 4.5, head_cy - 4.0, head_cx - 2.0, head_cy - 9.0)
            front_hair.cubicTo(head_cx - 6.0, head_cy - 4.5, head_cx - 11.5, head_cy - 5.0, head_cx - 15.8, head_cy + 2.0)
        else:
            front_hair.moveTo(head_cx + 15.8, head_cy + 2.0)
            front_hair.cubicTo(head_cx + 19.5, head_cy - 19.5, head_cx - 12.0, head_cy - 23.0, head_cx - 16.5, head_cy - 4.5)
            front_hair.cubicTo(head_cx - 10.0, head_cy - 9.5, head_cx - 4.5, head_cy - 4.0, head_cx + 2.0, head_cy - 9.0)
            front_hair.cubicTo(head_cx + 6.0, head_cy - 4.5, head_cx + 11.5, head_cy - 5.0, head_cx + 15.8, head_cy + 2.0)
        front_hair.closeSubpath()
        fgrad = QLinearGradient(head_cx, head_cy - 20.0, head_cx, head_cy - 2.0)
        fgrad.setColorAt(0.0, hair_mid)
        fgrad.setColorAt(1.0, hair_dark)
        p.setPen(QPen(outline, 1.15))
        p.setBrush(fgrad)
        p.drawPath(front_hair)

        p.setPen(QPen(QColor(hair_hi.red(), hair_hi.green(), hair_hi.blue(), 170), 2.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        shine_arc = QPainterPath()
        shine_arc.moveTo(head_cx - facing * 8.0, head_cy - 11.5)
        shine_arc.quadTo(head_cx, head_cy - 15.5, head_cx + facing * 8.5, head_cy - 11.0)
        p.drawPath(shine_arc)

        p.setPen(QPen(outline, 0.9))
        p.setBrush(hair_mid)
        lock_x = head_cx - facing * 13.5
        lock_path = QPainterPath()
        lock_path.moveTo(lock_x, head_cy - 3.0)
        lock_path.quadTo(
            lock_x - facing * 3.0, head_cy + 7.0, lock_x + facing * 2.5, head_cy + 14.5
        )
        lock_path.quadTo(lock_x + facing * 4.5, head_cy + 6.0, lock_x + facing * 3.8, head_cy - 2.0)
        lock_path.closeSubpath()
        p.drawPath(lock_path)

        p.setPen(QPen(ribbon_hi, 2.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        clip_x = head_cx - facing * 6.5
        p.drawLine(QPointF(clip_x - 3.0, head_cy - 9.0), QPointF(clip_x + 3.0, head_cy - 10.6))

        if st == "cooking":
            stir = math.sin(ph * 3.8) * 5.0
            hx, hy = 41.0 + stir * 0.7, -66.0 + math.cos(ph * 3.8) * 2.0
            p.setPen(QPen(QColor("#92400E"), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(hx, hy), QPointF(63.0 + stir * 0.5, -92.0))
            draw_girl_arm(8.0, -39.0, 23.0, -49.0, hx, hy, blouse_top)
        elif st == "gas_cough":
            draw_girl_arm(-6.0, -38.0, -10.0, -52.0, head_cx + 5.5, head_cy + 3.5, blouse_top)
            p.setPen(QPen(QColor("#DC2626"), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(head_cx + 15.0, head_cy + 1.5), QPointF(head_cx + 21.0, head_cy - 1.5))
            p.drawLine(QPointF(head_cx + 16.0, head_cy + 6.5), QPointF(head_cx + 23.0, head_cy + 6.5))
        elif st == "panic_shock":
            draw_girl_arm(9.0, -39.0, 24.0, -58.0, 21.0, -84.0, blouse_top)
        elif st == "panic_run":
            swing = -math.sin(ph * 14.0) * 14.0
            draw_girl_arm(8.0, -39.0, 21.0, -57.0 + swing * 0.4, 15.0, -80.0 + swing, blouse_top)
        elif st == "returning":
            sw = math.sin(ph * 6.5) * 8.5
            draw_girl_arm(9.0, -39.0, 13.0 + sw * 0.3, -21.0, 11.0 + sw, -4.0, blouse_top)

        p.restore()

        if st == "gas_cough":
            msg = "Ặc! Đang hút gas, mở cửa sổ!" if self.gas_vent_remaining > 0.0 else "ÁÁ! RÒ RỈ GAS! NGẠT QUÁ!"
            self._draw_speech_bubble(p, px, hip_y - 68.0, msg, QColor("#EA580C"), QColor("#C2410C"))
        elif st in ("panic_shock", "panic_run") and px > -12.0:
            self._draw_speech_bubble(p, max(54.0, px), hip_y - 72.0, "CHÁY RỒI! CHẠY MAU!", QColor("#DC2626"), QColor("#B91C1C"))
        elif self.safe_notice_remaining > 0.0 and px > 40.0:
            msg = "Hết gas rồi, an toàn!" if self.safe_notice_kind == "gas" else "May quá, an toàn rồi!"
            self._draw_speech_bubble(p, px, hip_y - 68.0, msg, QColor("#15803D"), QColor("#166534"))

    def _draw_sliding_window(self, p: QPainter, win_frame: QRectF):
        is_open = self.window_open_frac > 0.15
        badge_bg = QColor("#0D9488") if is_open else QColor("#64748B")
        badge_txt = "CỬA SỔ: MỞ" if is_open else "CỬA SỔ: ĐÓNG"
        badge = QRectF(win_frame.center().x() - 46.0, win_frame.top() - 22.0, 92.0, 17.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(badge_bg)
        p.drawRoundedRect(badge, 6.0, 6.0)
        p.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        p.setPen(QColor("#FFFFFF"))
        p.drawText(badge, Qt.AlignmentFlag.AlignCenter, badge_txt)

        p.setPen(QPen(QColor("#94A3B8"), 2.0))
        p.setBrush(QColor("#FFFFFF"))
        p.drawRoundedRect(win_frame, 3.0, 3.0)

        opening = win_frame.adjusted(6.0, 6.0, -6.0, -6.0)
        sky = QLinearGradient(opening.left(), opening.top(), opening.right(), opening.bottom())
        if is_open:
            sky.setColorAt(0.0, QColor("#7DD3FC"))
            sky.setColorAt(1.0, QColor("#E0F2FE"))
        else:
            sky.setColorAt(0.0, QColor("#CBE6FA"))
            sky.setColorAt(1.0, QColor("#EFF7FD"))
        p.fillRect(opening, sky)

        p.save()
        p.setClipRect(opening)

        half_w = opening.width() / 2.0
        slide_offset = self.window_open_frac * (half_w - 6.0)

        left_pane = QRectF(opening.left(), opening.top(), half_w, opening.height())
        p.setPen(QPen(QColor("#FFFFFF"), 3.0))
        p.setBrush(QColor(255, 255, 255, 85))
        p.drawRect(left_pane)
        p.setPen(QPen(QColor("#FFFFFF"), 2.0))
        p.drawLine(QPointF(left_pane.left(), left_pane.center().y()), QPointF(left_pane.right(), left_pane.center().y()))

        right_pane = QRectF(opening.left() + half_w - slide_offset, opening.top(), half_w, opening.height())
        p.setPen(QPen(QColor("#FFFFFF"), 3.2))
        p.setBrush(QColor(219, 234, 254, 130))
        p.drawRect(right_pane)
        p.setPen(QPen(QColor("#FFFFFF"), 2.0))
        p.drawLine(QPointF(right_pane.left(), right_pane.center().y()), QPointF(right_pane.right(), right_pane.center().y()))

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#475569"))
        p.drawRoundedRect(QRectF(right_pane.right() - 8.0, right_pane.center().y() - 11.0, 3.5, 22.0), 1.5, 1.5)

        if self.window_open_frac > 0.25:
            gap_left = right_pane.right() + 4.0
            gap_right = opening.right() - 2.0
            if gap_right - gap_left > 10.0:
                breeze_pen = QPen(QColor("#0284C7"), 1.8, Qt.PenStyle.DashLine)
                breeze_pen.setDashOffset((-self.phase * 10.0) % 16.0)
                p.setPen(breeze_pen)
                for by in (opening.top() + 26.0, opening.center().y(), opening.bottom() - 26.0):
                    p.drawLine(QPointF(gap_left, by), QPointF(gap_right, by))

        p.restore()

    def _draw_wall_gas_sensor(self, p: QPainter, rect: QRectF):
        if self.fire_on or self.gas >= 80.0:
            accent = QColor("#DC2626")
        elif self.gas >= GAS_OPEN_THRESHOLD:
            accent = QColor("#EA580C")
        else:
            accent = QColor("#16A34A")

        cx, cy = rect.center().x(), rect.center().y()
        rings = 3 if (self.fire_on or self.gas >= GAS_OPEN_THRESHOLD) else 1
        for i in range(rings):
            t = ((i / max(1, rings)) + self.phase * 0.25) % 1.0
            rx = rect.width() * 0.55 + t * 26.0
            ry = rect.height() * 0.55 + t * 20.0
            alpha = max(20, min(180, int(150 * (1.0 - t))))
            p.setPen(QPen(QColor(accent.red(), accent.green(), accent.blue(), alpha), 2.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(cx - rx, cy - ry, rx * 2.0, ry * 2.0), 14.0, 14.0)

        p.setPen(QPen(accent, 1.8))
        p.setBrush(QColor("#FFFFFF"))
        p.drawRoundedRect(rect, 9.0, 9.0)

        scr = rect.adjusted(7.0, 7.0, -7.0, -7.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#0F172A"))
        p.drawRoundedRect(scr, 5.0, 5.0)

        p.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        p.setPen(QColor("#CBD5E1"))
        p.drawText(
            QRectF(scr.left() + 4.0, scr.top() + 2.0, 44.0, 13.0),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            "MQ-2",
        )
        p.setPen(accent.lighter(130))
        p.drawText(
            QRectF(scr.left() + 36.0, scr.top() + 2.0, scr.width() - 40.0, 13.0),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            f"{int(round(self.gas))} ppm",
        )

        level = min(6, max(1, int(round((self.gas / 130.0) * 6.0))))
        bar_w = (scr.width() - 18.0) / 6.0
        for b in range(6):
            bh = 4.5 + b * 2.0
            bx = scr.left() + 5.0 + b * (bar_w + 1.6)
            by = scr.bottom() - 4.0 - bh
            if b < level:
                bc = QColor("#22C55E") if b < 2 else (QColor("#F59E0B") if b < 4 else QColor("#EF4444"))
            else:
                bc = QColor("#334155")
            p.setBrush(bc)
            p.drawRoundedRect(QRectF(bx, by, bar_w, bh), 1.2, 1.2)

    def _draw_ceiling_alarm(self, p: QPainter, x: float, y: float):
        if self.buzzer_on:
            r = 10.0 + 26.0 * (0.5 + 0.5 * math.sin(self.phase * 3.0))
            alpha = max(40, min(210, int(190 * (0.5 + 0.5 * math.cos(self.phase * 3.0)))))
            p.setPen(QPen(QColor(220, 38, 38, alpha), 2.8))
            p.setBrush(QColor(220, 38, 38, 42))
            p.drawEllipse(QPointF(x, y + 6.0), r, r)

        p.setPen(QPen(QColor("#94A3B8"), 1.2))
        p.setBrush(QColor("#FFFFFF"))
        p.drawRoundedRect(QRectF(x - 16.0, y - 1.0, 32.0, 10.0), 4.0, 4.0)
        led = QColor("#EF4444") if self.buzzer_on else QColor("#22C55E")
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(led)
        p.drawEllipse(QPointF(x, y + 4.0), 2.8, 2.8)

    def _draw_ceiling_sprinkler(self, p: QPainter, x: float, y: float):
        p.setPen(QPen(QColor("#64748B"), 2.0))
        p.setBrush(QColor("#CBD5E1"))
        p.drawRect(QRectF(x - 4.0, y - 1.0, 8.0, 14.0))
        p.setBrush(QColor("#38BDF8") if self.mist_on else QColor("#94A3B8"))
        nozzle = QPolygonF([
            QPointF(x - 9.0, y + 13.0),
            QPointF(x + 9.0, y + 13.0),
            QPointF(x + 5.0, y + 22.0),
            QPointF(x - 5.0, y + 22.0),
        ])
        p.drawPolygon(nozzle)

    def _draw_flame(self, p: QPainter, cx: float, by: float, width: float, height: float):
        for scale, color in [(1.0, QColor("#DC2626")), (0.72, QColor("#F97316")), (0.44, QColor("#FEF08A"))]:
            w = width * scale
            h = height * scale
            path = QPainterPath()
            path.moveTo(cx, by)
            path.cubicTo(cx - w, by - h * 0.25, cx - w * 0.65, by - h * 0.85, cx, by - h)
            path.cubicTo(cx + w * 0.65, by - h * 0.85, cx + w, by - h * 0.25, cx, by)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawPath(path)


class SmartKitchenApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Kitchen Dashboard - PyQt6")
        self.resize(1360, 820)
        self.setMinimumSize(1120, 700)

        logo_path = self._find_logo_path()
        if logo_path is not None:
            self.setWindowIcon(QIcon(str(logo_path)))

        self.theme_name = "modern"
        self.state = {
            "light": False,
            "hood": False,
            "mist": False,
            "buzzer": False,
            "window": False,
        }
        self.auto_mode = True
        self.fire_on = False
        self.window_open_frac = 0.0

        self.base_gas = 15.0
        self.gas = 15.0
        self.temp = 25.0
        self.hum = 55.0
        self.phase = 0.0

        self.auto_spray_delay = 0.0
        self.extinguish_remaining = 0.0
        self.ext_start_temp = 45.0
        self.ext_start_gas = 145.0

        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = 0.0
        self.vent_start_gas = 95.0
        self.vent_start_temp = 27.5

        self.safe_notice_remaining = 0.0
        self.safe_notice_kind = "fire"
        self.ui_tick = 0

        self.person_state = "cooking"
        self.person_x = PERSON_COOK_X
        self.person_shock_timer = 0.0

        self.temp_hist = [25.0 + 1.0 * math.sin(i * 1.1) + random.uniform(-0.25, 0.25) for i in range(56)]
        self.gas_hist = [12.0 + 2.0 * math.sin(i * 0.7) + random.uniform(-0.6, 0.6) for i in range(56)]
        self.temp_pred = self.compute_lstm_forecast(self.temp_hist, target_bias=0.55)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        outer_lay = QVBoxLayout(root)
        outer_lay.setContentsMargins(14, 12, 14, 12)
        outer_lay.setSpacing(10)

        # Thanh tiêu đề logo trường & thông tin sinh viên
        outer_lay.addWidget(self._build_header_banner(logo_path))

        main_row = QHBoxLayout()
        main_row.setSpacing(12)

        self.scene = KitchenSceneWidget()
        main_row.addWidget(self.scene, 47)

        self.panel_dashboard = self._build_dashboard_ui()
        self.panel_dashboard.setMinimumWidth(640)
        main_row.addWidget(self.panel_dashboard, 53)

        outer_lay.addLayout(main_row, 1)
        outer_lay.addWidget(self._build_demo_bar())

        self.sensor_timer = QTimer(self)
        self.sensor_timer.timeout.connect(self.step_simulation)
        self.sensor_timer.start(1000)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.step_animation)
        self.anim_timer.start(50)

        self.apply_theme()
        self.sync_ui()

    def _find_logo_path(self) -> Path | None:
        for filename in ("logo.png", "logo.jpg", "logo.jpeg", "logo.webp"):
            candidate = BASE_DIR / filename
            if candidate.exists():
                return candidate
        return None

    def _build_header_banner(self, logo_path: Path | None) -> QFrame:
        banner = self._make_frame("header_banner")
        banner.setFixedHeight(88)
        lay = QHBoxLayout(banner)
        lay.setContentsMargins(16, 6, 16, 6)
        lay.setSpacing(10)

        # Cột trái: Logo trường
        left_wrap = QWidget()
        left_wrap.setFixedWidth(230)
        l_lay = QHBoxLayout(left_wrap)
        l_lay.setContentsMargins(4, 0, 0, 0)
        lbl_logo = QLabel()
        lbl_logo.setFixedSize(72, 74)
        lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        loaded = False
        if logo_path is not None:
            pix = QPixmap(str(logo_path))
            if not pix.isNull():
                lbl_logo.setPixmap(
                    pix.scaled(
                        68,
                        72,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
                loaded = True
        if not loaded:
            lbl_logo.setText("HCMUTE")
            lbl_logo.setStyleSheet(
                "border: 1.5px dashed #94A3B8; border-radius: 8px; "
                "color: #1E3A8A; font-weight: bold; font-size: 11px;"
            )
            lbl_logo.setToolTip("Đặt file logo.png cùng thư mục với main.py để hiển thị logo.")

        l_lay.addWidget(lbl_logo)
        l_lay.addStretch(1)

        # Cột giữa: Tên trường / Khoa / Môn học
        center_wrap = QWidget()
        c_lay = QVBoxLayout(center_wrap)
        c_lay.setContentsMargins(0, 0, 0, 0)
        c_lay.setSpacing(2)
        c_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_uni = QLabel("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP.HCM")
        lbl_uni.setObjectName("lbl_uni")
        lbl_uni.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_faculty = QLabel("KHOA ĐIỆN - ĐIỆN TỬ")
        lbl_faculty.setObjectName("lbl_faculty")
        lbl_faculty.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_course = QLabel("CƠ SỞ VÀ ỨNG DỤNG IOT")
        lbl_course.setObjectName("lbl_course")
        lbl_course.setAlignment(Qt.AlignmentFlag.AlignCenter)

        c_lay.addWidget(lbl_uni)
        c_lay.addWidget(lbl_faculty)
        c_lay.addWidget(lbl_course)

        # Cột phải: Thông tin sinh viên (cùng chiều rộng cột trái để căn giữa tuyệt đối)
        right_wrap = QWidget()
        right_wrap.setFixedWidth(230)
        r_lay = QVBoxLayout(right_wrap)
        r_lay.setContentsMargins(0, 0, 4, 0)
        r_lay.setSpacing(4)
        r_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_name = QLabel("NGUYỄN THỊ TRÚC LAN")
        lbl_name.setObjectName("lbl_student_name")
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_mssv = QLabel("MSSV: 23161285")
        lbl_mssv.setObjectName("lbl_student_id")
        lbl_mssv.setAlignment(Qt.AlignmentFlag.AlignCenter)

        r_lay.addWidget(lbl_name)
        r_lay.addWidget(lbl_mssv)

        lay.addWidget(left_wrap)
        lay.addWidget(center_wrap, 1)
        lay.addWidget(right_wrap)
        return banner

    def _make_frame(self, name: str) -> QFrame:
        f = QFrame()
        f.setObjectName(name)
        f.setFrameShape(QFrame.Shape.StyledPanel)
        return f

    def _make_header(self, name: str, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName(name)
        lbl.setMinimumHeight(22)
        return lbl

    def _build_device_card(self, key: str, title: str, on_label: str = "ON", off_label: str = "OFF"):
        card = self._make_frame(f"card_{key}")
        lay = QHBoxLayout(card)
        lay.setContentsMargins(7, 7, 7, 7)
        lay.setSpacing(5)

        icon = QLabel()
        icon.setFixedSize(26, 26)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl = QLabel(title)
        lbl.setObjectName(f"lbl_{key}")
        lbl.setWordWrap(True)

        btn_on = QPushButton(on_label)
        btn_on.setFixedSize(44, 28)
        btn_on.clicked.connect(lambda: self.set_device(key, True))

        btn_off = QPushButton(off_label)
        btn_off.setFixedSize(46, 28)
        btn_off.clicked.connect(lambda: self.set_device(key, False))

        lay.addWidget(icon)
        lay.addWidget(lbl, 1)
        lay.addWidget(btn_on)
        lay.addWidget(btn_off)
        return card, icon, btn_on, btn_off

    def _build_sensor_card(self, key: str, title: str, initial_val: str, status_text: str | None = None):
        card = self._make_frame(f"card_{key}")
        lay = QHBoxLayout(card)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)

        icon = QLabel()
        icon.setFixedSize(28, 28)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        txt = QVBoxLayout()
        txt.setSpacing(1)
        lbl_t = QLabel(title)
        lbl_t.setObjectName(f"lbl_{key}_title")
        lbl_v = QLabel(initial_val)
        lbl_v.setObjectName(f"lbl_{key}_val")
        txt.addWidget(lbl_t)
        txt.addWidget(lbl_v)

        lbl_s = None
        if status_text is not None:
            lbl_s = QLabel(status_text)
            lbl_s.setObjectName(f"lbl_{key}_status")
            txt.addWidget(lbl_s)

        lay.addWidget(icon)
        lay.addLayout(txt, 1)
        return card, icon, lbl_v, lbl_s

    def _build_dashboard_ui(self) -> QFrame:
        panel = self._make_frame("panel_dashboard")
        lay_dash = QHBoxLayout(panel)
        lay_dash.setContentsMargins(10, 10, 10, 10)
        lay_dash.setSpacing(8)

        col_ctrl = self._make_frame("col_control")
        lc = QVBoxLayout(col_ctrl)
        lc.setContentsMargins(8, 8, 8, 8)
        lc.setSpacing(7)

        lc.addWidget(self._make_header("lbl_hdr_mode", "CHẾ ĐỘ HOẠT ĐỘNG"))
        card_mode = self._make_frame("card_mode")
        lm = QHBoxLayout(card_mode)
        lm.setContentsMargins(6, 6, 6, 6)
        lm.setSpacing(6)

        self.btn_mode_auto = QPushButton("Tự động")
        self.btn_mode_auto.setMinimumHeight(30)
        self.btn_mode_auto.clicked.connect(lambda: self.set_mode(True))

        self.btn_mode_manual = QPushButton("Thủ công")
        self.btn_mode_manual.setMinimumHeight(30)
        self.btn_mode_manual.clicked.connect(lambda: self.set_mode(False))

        lm.addWidget(self.btn_mode_auto, 1)
        lm.addWidget(self.btn_mode_manual, 1)
        lc.addWidget(card_mode)

        lc.addWidget(self._make_header("lbl_hdr_control", "ĐIỀU KHIỂN"))

        self.dev_icons: dict[str, QLabel] = {}
        self.dev_buttons: dict[str, tuple[QPushButton, QPushButton]] = {}
        device_specs = [
            ("light", "Đèn", "ON", "OFF"),
            ("hood", "Hút Mùi", "ON", "OFF"),
            ("mist", "Vòi Nước", "ON", "OFF"),
            ("buzzer", "Còi Báo Động", "ON", "OFF"),
            ("window", "Cửa Sổ", "MỞ", "ĐÓNG"),
        ]
        for key, title, on_lbl, off_lbl in device_specs:
            card, icon, b_on, b_off = self._build_device_card(key, title, on_lbl, off_lbl)
            self.dev_icons[key] = icon
            self.dev_buttons[key] = (b_on, b_off)
            lc.addWidget(card)
        lc.addStretch(1)

        col_sen = self._make_frame("col_sensor")
        ls = QVBoxLayout(col_sen)
        ls.setContentsMargins(8, 8, 8, 8)
        ls.setSpacing(8)
        ls.addWidget(self._make_header("lbl_hdr_sensor", "CẢM BIẾN"))

        c_temp, i_temp, self.lbl_temp_val, _ = self._build_sensor_card("temp", "Nhiệt độ", "25.0 °C")
        c_hum, i_hum, self.lbl_hum_val, _ = self._build_sensor_card("hum", "Độ ẩm", "55.0 %")
        c_gas, i_gas, self.lbl_gas_val, self.lbl_gas_status = self._build_sensor_card(
            "gas", "Gas (MQ2)", "15 ppm", "(An toàn)"
        )
        c_win, i_win, self.lbl_win_status_val, _ = self._build_sensor_card("win_status", "Cửa sổ", "ĐÓNG")
        self.dev_icons.update({"temp": i_temp, "hum": i_hum, "gas": i_gas, "win_status": i_win})
        ls.addWidget(c_temp)
        ls.addWidget(c_hum)
        ls.addWidget(c_gas)
        ls.addWidget(c_win)

        card_hint = self._make_frame("card_hint")
        lh = QVBoxLayout(card_hint)
        lh.setContentsMargins(8, 8, 8, 8)
        lh.setSpacing(4)
        lbl_ht = QLabel("Kịch bản hiện tại")
        lbl_ht.setObjectName("lbl_hint_title")
        self.lbl_hint_body = QLabel("")
        self.lbl_hint_body.setObjectName("lbl_hint_body")
        self.lbl_hint_body.setWordWrap(True)
        lh.addWidget(lbl_ht)
        lh.addWidget(self.lbl_hint_body)
        ls.addWidget(card_hint)
        ls.addStretch(1)

        col_chart = self._make_frame("col_chart")
        lch = QVBoxLayout(col_chart)
        lch.setContentsMargins(8, 8, 8, 8)
        lch.setSpacing(8)
        lch.addWidget(self._make_header("lbl_hdr_chart", "BIỂU ĐỒ GIÁM SÁT"))

        card_ct = self._make_frame("card_chart_temp")
        ct_lay = QVBoxLayout(card_ct)
        ct_lay.setContentsMargins(4, 4, 4, 4)
        self.chart_temp = LineChartWidget("Nhiệt độ (°C)", 20, 35, 70, show_pred=True)
        ct_lay.addWidget(self.chart_temp)

        card_cg = self._make_frame("card_chart_gas")
        cg_lay = QVBoxLayout(card_cg)
        cg_lay.setContentsMargins(4, 4, 4, 4)
        self.chart_gas = LineChartWidget("Gas (ppm)", 0, 50, 60, show_pred=False, threshold=GAS_OPEN_THRESHOLD)
        cg_lay.addWidget(self.chart_gas)

        lch.addWidget(card_ct, 1)
        lch.addWidget(card_cg, 1)

        lay_dash.addWidget(col_ctrl, 37)
        lay_dash.addWidget(col_sen, 22)
        lay_dash.addWidget(col_chart, 41)
        return panel

    def _build_demo_bar(self) -> QFrame:
        bar = self._make_frame("bar_demo")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(10, 6, 10, 6)
        lay.setSpacing(8)

        btn_safe = QPushButton("An toàn")
        btn_safe.clicked.connect(lambda: self.set_scenario("safe"))

        btn_gas = QPushButton("Rò rỉ Gas")
        btn_gas.clicked.connect(lambda: self.set_scenario("gas"))

        btn_fire = QPushButton("Cháy && Dập lửa")
        btn_fire.clicked.connect(lambda: self.set_scenario("fire"))

        lbl_g = QLabel("Mức Gas:")
        self.slider_gas = QSlider(Qt.Orientation.Horizontal)
        self.slider_gas.setRange(0, 180)
        self.slider_gas.setValue(15)
        self.slider_gas.setFixedWidth(140)
        self.slider_gas.valueChanged.connect(self.on_gas_slider)
        self.slider_gas.sliderReleased.connect(self.on_gas_slider_released)

        self.lbl_slider_val = QLabel("15 ppm")
        self.lbl_slider_val.setFixedWidth(54)

        self.btn_theme = QPushButton("Màu: Sáng bếp 3D")
        self.btn_theme.clicked.connect(self.toggle_theme)

        self.btn_view = QPushButton("Xem: Vẽ code")
        self.btn_view.clicked.connect(self.toggle_view_mode)

        btn_pick = QPushButton("Chọn ảnh ngoài")
        btn_pick.clicked.connect(self.pick_background_image)

        for w in (btn_safe, btn_gas, btn_fire, lbl_g, self.slider_gas, self.lbl_slider_val):
            lay.addWidget(w)
        lay.addStretch(1)
        for w in (self.btn_theme, self.btn_view, btn_pick):
            lay.addWidget(w)
        return bar

    def toggle_view_mode(self):
        if self.scene.use_external:
            self.scene.use_external = False
            self.btn_view.setText("Xem: Vẽ code")
            self.scene.update()
        else:
            if self.scene.external_pix and not self.scene.external_pix.isNull():
                self.scene.use_external = True
                self.btn_view.setText("Xem: Ảnh ngoài")
                self.scene.update()
            else:
                self.pick_background_image()

    def pick_background_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn ảnh căn bếp",
            str(BASE_DIR),
            "Images (*.png *.jpg *.jpeg *.webp)",
        )
        if file_path:
            pix = QPixmap(file_path)
            if not pix.isNull():
                self.scene.external_pix = pix
                self.scene.use_external = True
                self.btn_view.setText("Xem: Ảnh ngoài")
                self.scene.update()

    def _start_gas_venting(self):
        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = GAS_VENT_DURATION
        self.vent_start_gas = max(GAS_OPEN_THRESHOLD, self.gas)
        self.vent_start_temp = max(25.0, self.temp)
        self.safe_notice_remaining = 0.0

    def _finish_gas_venting(self):
        self.state["hood"] = False
        self.state["window"] = False
        self.state["buzzer"] = False
        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = 0.0
        self.base_gas = 15.0
        self.gas = 15.0
        self.temp = 25.0
        self.safe_notice_kind = "gas"
        self.safe_notice_remaining = 3.5

        self.slider_gas.blockSignals(True)
        self.slider_gas.setValue(15)
        self.slider_gas.blockSignals(False)
        self.lbl_slider_val.setText("15 ppm")

        self.gas_hist.append(15.0)
        self.gas_hist = self.gas_hist[-56:]
        self.temp_hist.append(25.0)
        self.temp_hist = self.temp_hist[-56:]
        self.temp_pred = self.compute_lstm_forecast(self.temp_hist, target_bias=0.35)
        self.sync_ui()

    def _check_manual_gas_vent(self):
        if (
            not self.fire_on
            and self.gas >= GAS_OPEN_THRESHOLD
            and self.state["hood"]
            and self.state["window"]
            and self.gas_vent_remaining <= 0.0
        ):
            self._start_gas_venting()

    def _apply_auto_gas_rules(self, schedule_vent: bool = True):
        if not self.auto_mode:
            return
        if self.fire_on:
            self.auto_vent_delay = 0.0
            self.gas_vent_remaining = 0.0
            self.state["hood"] = True
            self.state["buzzer"] = True
            self.state["window"] = self.gas >= GAS_OPEN_THRESHOLD
        elif self.base_gas >= GAS_OPEN_THRESHOLD:
            self.state["window"] = True
            self.state["hood"] = True
            self.state["buzzer"] = True
            if schedule_vent and self.gas_vent_remaining <= 0.0:
                self.auto_vent_delay = AUTO_VENT_DELAY
        else:
            self.auto_vent_delay = 0.0
            self.gas_vent_remaining = 0.0
            self.state["window"] = False
            self.state["hood"] = False
            self.state["buzzer"] = False

    def set_mode(self, is_auto: bool):
        self.auto_mode = is_auto
        if is_auto:
            self._apply_auto_gas_rules(schedule_vent=True)
            if self.fire_on:
                self.state["buzzer"] = True
                self.state["hood"] = True
                self.state["window"] = self.gas >= GAS_OPEN_THRESHOLD
                if not self.state["mist"]:
                    self.auto_spray_delay = AUTO_SPRAY_DELAY
        else:
            self.auto_spray_delay = 0.0
            self.auto_vent_delay = 0.0
        self.sync_ui()

    def on_gas_slider(self, value: int):
        self.base_gas = float(value)
        self.gas = float(value)
        self.gas_vent_remaining = 0.0
        self.lbl_slider_val.setText(f"{value} ppm")
        if self.auto_mode and self.extinguish_remaining <= 0.0:
            self._apply_auto_gas_rules(schedule_vent=not self.slider_gas.isSliderDown())
        elif not self.auto_mode and value < GAS_OPEN_THRESHOLD:
            self.auto_vent_delay = 0.0
        self.sync_ui()

    def on_gas_slider_released(self):
        if self.auto_mode and not self.fire_on and self.base_gas >= GAS_OPEN_THRESHOLD:
            self._apply_auto_gas_rules(schedule_vent=True)
            self.sync_ui()

    def toggle_theme(self):
        self.theme_name = "pink" if self.theme_name == "modern" else "modern"
        self.apply_theme()

    def apply_theme(self):
        theme = THEMES[self.theme_name]
        self.setStyleSheet(build_stylesheet(theme))
        self.btn_theme.setText(theme["label"])
        self.chart_temp.set_theme(theme)
        self.chart_gas.set_theme(theme)
        for key, lbl in self.dev_icons.items():
            size = 28 if key in ("temp", "hum", "gas", "win_status") else 26
            lbl.setPixmap(make_icon_pixmap(key, size, self.theme_name))
        self.update_mode_buttons()
        self.update_device_buttons()

    def _start_extinguishing(self):
        self.auto_spray_delay = 0.0
        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = 0.0
        self.extinguish_remaining = EXTINGUISH_DURATION
        self.ext_start_temp = max(28.0, self.temp)
        self.ext_start_gas = max(20.0, self.gas)
        self.safe_notice_remaining = 0.0

    def _finish_extinguish(self):
        self.fire_on = False
        self.state["mist"] = False
        self.state["buzzer"] = False
        self.state["hood"] = False
        self.state["window"] = False
        self.auto_spray_delay = 0.0
        self.extinguish_remaining = 0.0
        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = 0.0
        self.base_gas = 15.0
        self.gas = 15.0
        self.temp = 25.0
        self.hum = 56.0
        self.safe_notice_kind = "fire"
        self.safe_notice_remaining = 4.0

        self.slider_gas.blockSignals(True)
        self.slider_gas.setValue(15)
        self.slider_gas.blockSignals(False)
        self.lbl_slider_val.setText("15 ppm")

        self.temp_hist.append(25.0)
        self.temp_hist = self.temp_hist[-56:]
        self.gas_hist.append(15.0)
        self.gas_hist = self.gas_hist[-56:]
        self.temp_pred = self.compute_lstm_forecast(self.temp_hist, target_bias=0.35)
        self.sync_ui()

    def set_device(self, name: str, on: bool):
        if name == "mist":
            if on:
                self.state["mist"] = True
                if self.fire_on:
                    self._start_extinguishing()
            else:
                self.state["mist"] = False
                self.auto_spray_delay = 0.0
                if self.extinguish_remaining > 0.0:
                    self.base_gas = round(self.gas)
                    self.extinguish_remaining = 0.0
        elif name in ("hood", "window"):
            self.state[name] = on
            if on:
                self._check_manual_gas_vent()
            elif self.gas_vent_remaining > 0.0 or self.auto_vent_delay > 0.0:
                self.auto_vent_delay = 0.0
                if self.gas_vent_remaining > 0.0:
                    self.base_gas = round(self.gas)
                    self.gas_vent_remaining = 0.0
        else:
            self.state[name] = on
        self.sync_ui()

    def set_scenario(self, scen: str):
        self.auto_spray_delay = 0.0
        self.extinguish_remaining = 0.0
        self.auto_vent_delay = 0.0
        self.gas_vent_remaining = 0.0
        self.safe_notice_remaining = 0.0

        self.slider_gas.blockSignals(True)
        if scen == "safe":
            self.fire_on = False
            self.temp, self.hum = 25.0, 55.0
            self.base_gas = self.gas = 15.0
            self.slider_gas.setValue(15)
            self.state["mist"] = False
            self.state["buzzer"] = False
            self.state["hood"] = False
            self.state["window"] = False
        elif scen == "gas":
            self.fire_on = False
            self.temp, self.hum = 27.5, 56.0
            self.base_gas = self.gas = 95.0
            self.slider_gas.setValue(95)
            self.state["mist"] = False
            self.state["buzzer"] = True
            if self.auto_mode:
                self.state["window"] = True
                self.state["hood"] = True
                self.auto_vent_delay = AUTO_VENT_DELAY
            else:
                self.state["window"] = False
                self.state["hood"] = False
        elif scen == "fire":
            self.fire_on = True
            self.temp, self.hum = 45.0, 48.0
            self.base_gas = self.gas = 145.0
            self.slider_gas.setValue(145)
            self.state["mist"] = False
            self.state["buzzer"] = True
            if self.auto_mode:
                self.state["hood"] = True
                self.state["window"] = True
                self.auto_spray_delay = AUTO_SPRAY_DELAY
            else:
                self.state["hood"] = False
                self.state["window"] = False
            if self.person_state != "safe_outside":
                self.person_state = "panic_shock"
                self.person_shock_timer = 0.35
        self.lbl_slider_val.setText(f"{int(round(self.base_gas))} ppm")
        self.slider_gas.blockSignals(False)
        self.sync_ui()

    def compute_lstm_forecast(self, data: list[float], steps: int = 12, target_bias: float = 0.0) -> list[float]:
        last = data[-1]
        slope = (data[-1] - data[-5]) / 4.0 if len(data) >= 5 else 0.0
        out = []
        val = last
        for i in range(1, steps + 1):
            drift = max(-0.4, min(0.8, slope * 0.55 + target_bias))
            val = val + drift + math.sin(i * 0.9) * 0.15
            out.append(round(val, 2))
        return out

    def step_simulation(self):
        if self.extinguish_remaining > 0.0:
            bias = -0.35
        elif self.gas_vent_remaining > 0.0:
            bias = -0.15
        elif self.fire_on:
            self.temp = max(38.0, min(58.0, self.temp + random.uniform(-0.8, 1.8)))
            self.hum = max(38.0, self.hum - 0.4)
            self.gas = max(90.0, min(180.0, self.base_gas + random.uniform(-2.0, 3.0)))
            bias = 0.65
        elif self.base_gas >= GAS_OPEN_THRESHOLD:
            self.temp = max(25.5, min(30.5, self.temp + random.uniform(-0.4, 0.5)))
            self.hum = max(50.0, min(62.0, self.hum + random.uniform(-0.5, 0.5)))
            self.gas = max(0.0, min(180.0, self.base_gas + random.uniform(-2.0, 2.5)))
            bias = 0.25
        else:
            self.temp = max(23.5, min(27.5, self.temp + random.uniform(-0.7, 0.7)))
            self.hum = max(50.0, min(62.0, self.hum + random.uniform(-0.7, 0.7)))
            self.gas = max(0.0, min(180.0, self.base_gas + random.uniform(-1.2, 1.2)))
            bias = 0.45 if self.temp > 24.5 else 0.3

        self.temp_hist.append(round(self.temp, 2))
        self.temp_hist = self.temp_hist[-56:]
        self.gas_hist.append(round(self.gas, 2))
        self.gas_hist = self.gas_hist[-56:]
        self.temp_pred = self.compute_lstm_forecast(self.temp_hist, target_bias=bias)

        self.sync_ui()

    def _update_person_motion(self, dt: float):
        if self.fire_on:
            if self.person_state == "panic_shock":
                self.person_shock_timer -= dt
                if self.person_shock_timer <= 0.0:
                    self.person_state = "panic_run"
            elif self.person_state == "panic_run":
                self.person_x -= 165.0 * dt
                if self.person_x <= PERSON_EXIT_X:
                    self.person_x = PERSON_EXIT_X
                    self.person_state = "safe_outside"
            elif self.person_state != "safe_outside":
                self.person_state = "panic_shock"
                self.person_shock_timer = 0.35
        elif self.gas >= GAS_OPEN_THRESHOLD:
            self.person_state = "gas_cough"
            diff = PERSON_GAS_X - self.person_x
            if abs(diff) > 2.0:
                speed = 115.0 * dt
                self.person_x += speed if diff > 0 else -speed
            else:
                self.person_x = PERSON_GAS_X
        else:
            if self.person_x < PERSON_COOK_X - 2.0:
                self.person_state = "returning"
                self.person_x = min(PERSON_COOK_X, self.person_x + 115.0 * dt)
            else:
                self.person_x = PERSON_COOK_X
                self.person_state = "cooking"

    def step_animation(self):
        dt = 0.05
        self.phase = (self.phase + 0.08) % (200.0 * math.pi)
        self.ui_tick += 1

        target_win = 1.0 if self.state["window"] else 0.0
        if abs(self.window_open_frac - target_win) > 0.005:
            step = dt * 2.8
            if self.window_open_frac < target_win:
                self.window_open_frac = min(target_win, self.window_open_frac + step)
            else:
                self.window_open_frac = max(target_win, self.window_open_frac - step)

        if self.safe_notice_remaining > 0.0:
            self.safe_notice_remaining = max(0.0, self.safe_notice_remaining - dt)

        if self.auto_mode and self.fire_on and not self.state["mist"] and self.auto_spray_delay > 0.0:
            self.auto_spray_delay = max(0.0, self.auto_spray_delay - dt)
            if self.auto_spray_delay <= 0.0:
                self.state["mist"] = True
                self._start_extinguishing()
                self._update_person_motion(dt)
                self.sync_ui()
                return

        if (
            self.auto_mode
            and not self.fire_on
            and self.gas >= GAS_OPEN_THRESHOLD
            and self.state["hood"]
            and self.state["window"]
            and self.gas_vent_remaining <= 0.0
            and self.auto_vent_delay > 0.0
            and not self.slider_gas.isSliderDown()
        ):
            self.auto_vent_delay = max(0.0, self.auto_vent_delay - dt)
            if self.auto_vent_delay <= 0.0:
                self._start_gas_venting()
                self._update_person_motion(dt)
                self.sync_ui()
                return

        if self.fire_on and self.state["mist"] and self.extinguish_remaining > 0.0:
            self.extinguish_remaining = max(0.0, self.extinguish_remaining - dt)
            frac = self.extinguish_remaining / EXTINGUISH_DURATION
            self.temp = 25.0 + (self.ext_start_temp - 25.0) * frac
            self.gas = 15.0 + (self.ext_start_gas - 15.0) * frac
            self.hum = min(76.0, 56.0 + (1.0 - frac) * 16.0)
            if self.extinguish_remaining <= 0.0:
                self._finish_extinguish()
                return
            if self.ui_tick % 3 == 0:
                self.sync_labels_only()

        if (
            not self.fire_on
            and self.state["hood"]
            and self.state["window"]
            and self.gas_vent_remaining > 0.0
        ):
            self.gas_vent_remaining = max(0.0, self.gas_vent_remaining - dt)
            frac = self.gas_vent_remaining / GAS_VENT_DURATION
            self.gas = 15.0 + (self.vent_start_gas - 15.0) * frac
            self.base_gas = self.gas
            self.temp = 25.0 + (self.vent_start_temp - 25.0) * frac

            if self.ui_tick % 2 == 0:
                self.slider_gas.blockSignals(True)
                self.slider_gas.setValue(int(round(self.gas)))
                self.slider_gas.blockSignals(False)
                self.lbl_slider_val.setText(f"{int(round(self.gas))} ppm")
                self.sync_labels_only()

            if self.gas_vent_remaining <= 0.0:
                self._finish_gas_venting()
                return

        self._update_person_motion(dt)
        self._push_scene()

    def _push_scene(self):
        flame_scale = (
            max(0.12, self.extinguish_remaining / EXTINGUISH_DURATION)
            if (self.fire_on and self.state["mist"] and self.extinguish_remaining > 0.0)
            else 1.0
        )
        self.scene.sync_state(
            light_on=self.state["light"],
            hood_on=self.state["hood"],
            mist_on=self.state["mist"],
            buzzer_on=self.state["buzzer"],
            window_on=self.state["window"],
            window_open_frac=self.window_open_frac,
            fire_on=self.fire_on,
            flame_scale=flame_scale,
            auto_mode=self.auto_mode,
            auto_spray_delay=self.auto_spray_delay,
            extinguish_remaining=self.extinguish_remaining,
            auto_vent_delay=self.auto_vent_delay,
            gas_vent_remaining=self.gas_vent_remaining,
            safe_notice_remaining=self.safe_notice_remaining,
            safe_notice_kind=self.safe_notice_kind,
            gas=self.gas,
            temp=self.temp,
            phase=self.phase,
            person_state=self.person_state,
            person_x=self.person_x,
        )

    def update_mode_buttons(self):
        t = THEMES[self.theme_name]
        if self.auto_mode:
            self.btn_mode_auto.setStyleSheet(
                f"background-color: {t['mode_auto_bg']}; color: white; border: none; border-radius: 6px; font-weight: bold; font-size: 11px;"
            )
            self.btn_mode_manual.setStyleSheet(
                f"background-color: {t['btn_off_bg']}; color: {t['btn_off_txt']}; border: none; border-radius: 6px; font-weight: bold; font-size: 11px;"
            )
            self.lbl_hint_body.setText(
                "Cháy: người chạy đi → tự phun nước 3s → an toàn.\n"
                "Gas ≥ 50 ppm: người bịt mũi → tự mở Cửa Sổ & Hút Mùi 4s → an toàn."
            )
        else:
            self.btn_mode_auto.setStyleSheet(
                f"background-color: {t['btn_off_bg']}; color: {t['btn_off_txt']}; border: none; border-radius: 6px; font-weight: bold; font-size: 11px;"
            )
            self.btn_mode_manual.setStyleSheet(
                f"background-color: {t['mode_manual_bg']}; color: white; border: none; border-radius: 6px; font-weight: bold; font-size: 11px;"
            )
            self.lbl_hint_body.setText(
                "Cháy: tự bấm ON Vòi Nước để dập.\n"
                "Gas: tự bật Hút Mùi + MỞ Cửa Sổ để hút sạch về an toàn."
            )

    def update_device_buttons(self):
        theme = THEMES[self.theme_name]
        for key, (b_on, b_off) in self.dev_buttons.items():
            active = self.state[key]
            if active:
                on_color = (
                    theme["danger_txt"] if key == "buzzer"
                    else "#0284C7" if key == "mist"
                    else "#0D9488" if key in ("hood", "window")
                    else theme["btn_active_on"]
                )
                b_on.setStyleSheet(
                    f"background-color: {on_color}; color: white; border: none; border-radius: 6px; font-weight: bold; font-size: 10px;"
                )
                b_off.setStyleSheet(
                    f"background-color: {theme['btn_off_bg']}; color: {theme['btn_off_txt']}; border: none; border-radius: 6px; font-weight: bold; font-size: 10px;"
                )
            else:
                b_on.setStyleSheet(
                    f"background-color: {theme['btn_off_bg']}; color: {theme['btn_off_txt']}; border: none; border-radius: 6px; font-weight: bold; font-size: 10px;"
                )
                b_off.setStyleSheet(
                    f"background-color: {theme['btn_active_off']}; color: white; border: none; border-radius: 6px; font-weight: bold; font-size: 10px;"
                )

    def sync_labels_only(self):
        theme = THEMES[self.theme_name]
        self.lbl_temp_val.setText(f"{self.temp:.1f} °C")
        self.lbl_hum_val.setText(f"{self.hum:.1f} %")
        self.lbl_gas_val.setText(f"{int(round(self.gas))} ppm")

        if self.lbl_gas_status is not None:
            if self.fire_on or self.gas >= 80.0:
                self.lbl_gas_status.setText("(Nguy hiểm)")
                self.lbl_gas_status.setStyleSheet(f"color: {theme['danger_txt']}; font-weight: bold; font-size: 10px;")
            elif self.gas >= GAS_OPEN_THRESHOLD:
                self.lbl_gas_status.setText("(Cảnh báo)")
                self.lbl_gas_status.setStyleSheet(f"color: {theme['warn_txt']}; font-weight: bold; font-size: 10px;")
            else:
                self.lbl_gas_status.setText("(An toàn)")
                self.lbl_gas_status.setStyleSheet(f"color: {theme['safe_txt']}; font-weight: 700; font-size: 10px;")

        if self.state["window"]:
            self.lbl_win_status_val.setText("MỞ")
            self.lbl_win_status_val.setStyleSheet("color: #0D9488; font-weight: bold; font-size: 15px;")
        else:
            self.lbl_win_status_val.setText("ĐÓNG")
            self.lbl_win_status_val.setStyleSheet(f"color: {theme['text_main']}; font-weight: bold; font-size: 15px;")

    def sync_ui(self):
        self.sync_labels_only()
        self.chart_temp.set_data(self.temp_hist, self.temp_pred)
        self.chart_gas.set_data(self.gas_hist)
        self.update_mode_buttons()
        self.update_device_buttons()
        self._push_scene()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = SmartKitchenApp()
    win.show()
    sys.exit(app.exec())