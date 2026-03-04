import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QGridLayout, QSlider, QLabel, QGroupBox, 
                             QDoubleSpinBox, QPushButton, QComboBox, QLCDNumber, QFrame, QCheckBox)
from PyQt5.QtCore import Qt
import pyqtgraph as pg

class LabViewReplicaFourPanel(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("1 kW Solar Array Simulator - 4 Panel Irradiation")
        self.resize(1300, 850)
        
        # State Variables
        self.is_on = True
        
        self.init_ui()
        self.update_sim()

    def init_ui(self):
        # 1. Main Style
        self.setStyleSheet("""
            QMainWindow { background-color: #d0d0d0; }
            QGroupBox { 
                border: 2px solid #888; border-radius: 5px; margin-top: 10px; 
                font-weight: bold; background-color: #e0e0e0;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px; }
            QLabel { font-family: 'Arial'; font-size: 10px; color: #333; font-weight: bold; }
            QPushButton { 
                background-color: #00AA00; color: white; border-radius: 15px; 
                font-weight: bold; font-size: 14px; border: 2px solid #005500;
            }
            QPushButton:checked { background-color: #FF0000; border: 2px solid #880000; }
            QLCDNumber { background-color: #ccffcc; color: #000; border: 1px solid #555; }
            QDoubleSpinBox { font-size: 12px; padding: 2px; }
            QSlider::groove:vertical { background: #bbb; width: 8px; border-radius: 4px; }
            QSlider::handle:vertical { background: #0066cc; height: 14px; margin: 0 -4px; border-radius: 4px; }
            QSlider::sub-page:vertical { background: #bbb; }
            QSlider::add-page:vertical { background: #66ccff; }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        # ================= LEFT COLUMN (Controls) =================
        left_frame = QFrame()
        left_frame.setFixedWidth(260) 
        left_panel = QVBoxLayout(left_frame)
        
        # --- 4-PANEL IRRADIATION SLIDERS ---
        irr_grp = QGroupBox("Irradiation (G1 - G4)")
        irr_layout = QHBoxLayout() # Horizontal layout to hold 4 vertical sliders
        
        self.sliders_g = []
        self.labels_g = []
        
        for i in range(4):
            v_layout = QVBoxLayout()
            
            # Label Top
            lbl_title = QLabel(f"G{i+1}")
            lbl_title.setAlignment(Qt.AlignCenter)
            v_layout.addWidget(lbl_title)
            
            # Slider
            sl = QSlider(Qt.Vertical)
            sl.setRange(0, 1000)
            sl.setValue(1000) # Default to max sun
            sl.valueChanged.connect(self.update_sim)
            sl.valueChanged.connect(lambda val, idx=i: self.labels_g[idx].setText(str(val)))
            self.sliders_g.append(sl)
            v_layout.addWidget(sl)
            
            # Label Bottom (Value)
            lbl_val = QLabel("1000")
            lbl_val.setAlignment(Qt.AlignCenter)
            self.labels_g.append(lbl_val)
            v_layout.addWidget(lbl_val)
            
            irr_layout.addLayout(v_layout)

        irr_grp.setLayout(irr_layout)
        left_panel.addWidget(irr_grp)
        # -----------------------------------

        # Area Input
        area_grp = QGroupBox("Area in m^2")
        area_layout = QVBoxLayout()
        self.spin_area = QDoubleSpinBox()
        self.spin_area.setRange(0.001, 100.0)
        self.spin_area.setDecimals(3)
        self.spin_area.setValue(0.009)
        self.spin_area.valueChanged.connect(self.update_sim)
        area_layout.addWidget(self.spin_area)
        area_grp.setLayout(area_layout)
        left_panel.addWidget(area_grp)

        # RLC Load
        rlc_grp = QGroupBox("RLC Load Settings")
        rlc_layout = QGridLayout()
        
        rlc_layout.addWidget(QLabel("R (Ω):"), 0, 0)
        self.spin_r = QDoubleSpinBox()
        self.spin_r.setRange(0.1, 1000.0); self.spin_r.setValue(10.0)
        self.spin_r.valueChanged.connect(self.update_sim)
        rlc_layout.addWidget(self.spin_r, 0, 1)
        
        rlc_layout.addWidget(QLabel("L (mH):"), 1, 0)
        self.spin_l = QDoubleSpinBox()
        self.spin_l.setRange(0.0, 1000.0); self.spin_l.setValue(100.0)
        rlc_layout.addWidget(self.spin_l, 1, 1)
        
        rlc_layout.addWidget(QLabel("C (µF):"), 2, 0)
        self.spin_c = QDoubleSpinBox()
        self.spin_c.setRange(0.0, 5000.0); self.spin_c.setValue(470.0)
        rlc_layout.addWidget(self.spin_c, 2, 1)

        self.check_rlc_active = QCheckBox("Active RLC Load")
        self.check_rlc_active.setChecked(True)
        self.check_rlc_active.toggled.connect(self.update_sim)
        rlc_layout.addWidget(self.check_rlc_active, 3, 0, 1, 2)

        rlc_grp.setLayout(rlc_layout)
        left_panel.addWidget(rlc_grp)

        # ON/OFF Switch
        self.btn_power = QPushButton("ON / OFF")
        self.btn_power.setCheckable(True)
        self.btn_power.setFixedHeight(50)
        self.btn_power.clicked.connect(self.toggle_power)
        left_panel.addWidget(self.btn_power)

        # LEDs
        led_layout = QHBoxLayout()
        self.led1 = QLabel("⬤"); self.led1.setStyleSheet("color: #00FF00; font-size: 20px;")
        self.led2 = QLabel("⬤"); self.led2.setStyleSheet("color: #006600; font-size: 20px;")
        led_layout.addWidget(self.led1); led_layout.addWidget(self.led2)
        led_frame_grp = QGroupBox("Activation"); led_frame_grp.setLayout(led_layout)
        left_panel.addWidget(led_frame_grp)
        
        left_panel.addStretch()
        main_layout.addWidget(left_frame)

        # ================= CENTER COLUMN (Graph + Physics) =================
        center_panel = QVBoxLayout()
        
        # 1. GRAPH
        self.plot = pg.PlotWidget(background='w')
        self.plot.showGrid(x=True, y=True, alpha=0.5)
        self.plot.setLabel('left', 'Current (I)', color='b', units='A')
        self.plot.setLabel('right', 'Power (W)', color='r', units='W')
        self.plot.setLabel('bottom', 'Voltage (V)', units='V')
        
        self.curve_i = self.plot.plot(pen=pg.mkPen('b', width=3), name="I-V")
        self.curve_load = self.plot.plot(pen=pg.mkPen('g', width=2, style=Qt.DashLine), name="Load Line")
        
        self.p_view = pg.ViewBox()
        self.plot.scene().addItem(self.p_view)
        self.plot.getAxis('right').linkToView(self.p_view)
        self.p_view.setXLink(self.plot.getViewBox())
        self.curve_p = pg.PlotDataItem(pen=pg.mkPen('r', width=3), name="P-V")
        self.p_view.addItem(self.curve_p)
        
        self.dot_i = self.plot.plot(pen=None, symbol='o', symbolBrush='b', symbolSize=12)
        self.dot_p = pg.ScatterPlotItem(pen=pg.mkPen('r'), brush=pg.mkBrush('r'), size=12)
        self.p_view.addItem(self.dot_p)

        center_panel.addWidget(self.plot, 5)

        # 2. MANUAL SCAN SLIDER
        load_layout = QHBoxLayout()
        load_layout.addWidget(QLabel("Manual Bias Scan (Disable RLC):"))
        self.scan_slider = QSlider(Qt.Horizontal)
        self.scan_slider.setRange(0, 4500)
        self.scan_slider.valueChanged.connect(self.update_sim)
        self.scan_slider.setEnabled(False)
        load_layout.addWidget(self.scan_slider)
        center_panel.addLayout(load_layout)

        # 3. PHYSICS INPUTS
        params_grp = QGroupBox("Solar Physics Parameters")
        params_layout = QGridLayout()
        
        self.spin_voc = self.add_param(params_layout, "Voc", 36.0, 0, 0)
        self.spin_isc = self.add_param(params_layout, "Isc", 6.0, 0, 1)
        self.spin_tc = self.add_param(params_layout, "Tc", 0.001, 0, 2, step=0.001)
        self.spin_vg = self.add_param(params_layout, "vg", 1.12, 0, 3)
        self.spin_dq = self.add_param(params_layout, "Dq", 1.2, 0, 4)
        self.spin_rs = self.add_param(params_layout, "Rs", 0.0, 0, 5)
        
        temp_frame = QVBoxLayout()
        temp_frame.addWidget(QLabel("Operating Temp (K)"))
        self.temp_bar = QSlider(Qt.Horizontal)
        self.temp_bar.setRange(200, 400); self.temp_bar.setValue(298)
        self.temp_bar.setStyleSheet("QSlider::handle:horizontal {background-color: red;}")
        self.temp_bar.valueChanged.connect(lambda: self.lbl_temp.setText(str(self.temp_bar.value())))
        self.temp_bar.valueChanged.connect(self.update_sim)
        self.lbl_temp = QLabel("298")
        temp_frame.addWidget(self.temp_bar)
        temp_frame.addWidget(self.lbl_temp)
        params_layout.addLayout(temp_frame, 0, 6)
        
        params_grp.setLayout(params_layout)
        center_panel.addWidget(params_grp, 1)
        main_layout.addLayout(center_panel, 1)

        # ================= RIGHT COLUMN (Outputs) =================
        right_frame = QFrame()
        right_frame.setFixedWidth(240)
        right_panel = QVBoxLayout(right_frame)

        meas_grp = QGroupBox("Measured Parameters")
        meas_layout = QGridLayout()
        self.lcd_i = self.add_lcd(meas_layout, "A", 0)
        self.lcd_v = self.add_lcd(meas_layout, "V", 1)
        self.lcd_p = self.add_lcd(meas_layout, "P", 2)
        meas_grp.setLayout(meas_layout)
        right_panel.addWidget(meas_grp)

        right_panel.addSpacing(20)

        calc_grp = QGroupBox("Calculated Parameters")
        calc_layout = QGridLayout()
        self.res_imp = self.add_result(calc_layout, "Impp", "A", 0)
        self.res_vmp = self.add_result(calc_layout, "Vmpp", "V", 1)
        self.res_pmp = self.add_result(calc_layout, "Mpp", "W", 2)
        self.res_ff = self.add_result(calc_layout, "FF", "%", 3)
        self.res_eff = self.add_result(calc_layout, "Eff", "%", 4)
        calc_grp.setLayout(calc_layout)
        right_panel.addWidget(calc_grp)

        right_panel.addStretch()
        main_layout.addWidget(right_frame)

        self.plot.getViewBox().sigResized.connect(self.update_views)
        self.toggle_power()

    def add_param(self, layout, name, val, r, c, step=0.1):
        layout.addWidget(QLabel(name), r, c*2)
        sb = QDoubleSpinBox()
        sb.setRange(0, 100); sb.setValue(val); sb.setSingleStep(step)
        sb.setDecimals(3)
        sb.valueChanged.connect(self.update_sim)
        layout.addWidget(sb, r, c*2+1)
        return sb

    def add_lcd(self, layout, label, row):
        lcd = QLCDNumber()
        lcd.setDigitCount(5)
        layout.addWidget(lcd, row, 0)
        layout.addWidget(QLabel(label, styleSheet="font-size: 16pt; font-weight: bold; color: blue;"), row, 1)
        return lcd

    def add_result(self, layout, name, unit, row):
        lbl_val = QLabel("0.00")
        lbl_val.setStyleSheet("font-size: 14pt; background: #fff; border: 1px solid #aaa; padding: 2px;")
        layout.addWidget(QLabel(name), row, 0)
        layout.addWidget(lbl_val, row, 1)
        layout.addWidget(QLabel(unit), row, 2)
        return lbl_val

    def toggle_power(self):
        if self.btn_power.isChecked():
            self.is_on = False
            self.btn_power.setText("OFF")
            self.btn_power.setStyleSheet("background-color: #AA0000; color: white; border-radius: 15px; border: 2px solid #550000;")
            self.led1.setStyleSheet("color: #003300; font-size: 20px;")
        else:
            self.is_on = True
            self.btn_power.setText("ON")
            self.btn_power.setStyleSheet("background-color: #00AA00; color: white; border-radius: 15px; border: 2px solid #005500;")
            self.led1.setStyleSheet("color: #00FF00; font-size: 20px;")
        self.update_sim()

    def update_views(self):
        self.p_view.setGeometry(self.plot.getViewBox().sceneBoundingRect())

    def update_sim(self):
        if not self.is_on:
            return
        
        # --- NEW: CALCULATE AVERAGE G FROM 4 SLIDERS ---
        g_values = [s.value() for s in self.sliders_g]
        G_avg = sum(g_values) / 4.0
        # -----------------------------------------------

        Area = self.spin_area.value()
        T_k = self.temp_bar.value()
        
        Voc_ref = self.spin_voc.value()
        Isc_ref = self.spin_isc.value()
        Tc = self.spin_tc.value()
        n = self.spin_dq.value()
        
        # Solar Physics (Using G_avg)
        delta_T = T_k - 298
        Voc_act = Voc_ref * (1 - Tc * delta_T) 
        Isc_act = Isc_ref * (G_avg / 1000.0) # Uses Average Irradiance
        if Voc_act < 0: Voc_act = 0
        
        V = np.linspace(0, Voc_act, 100)
        Vt = (n * 1.38e-23 * T_k) / 1.6e-19
        if Vt == 0: Vt = 0.025
        
        try:
            # I0 calculation
            I0 = Isc_act / (np.exp(Voc_act / (Vt * 60))) 
            I = Isc_act - I0 * (np.exp(V / (Vt * 60)) - 1)
        except:
            I = np.zeros_like(V)
            
        I = np.maximum(I, 0)
        P = V * I

        # Load Point Calculation
        is_rlc_mode = self.check_rlc_active.isChecked()
        self.scan_slider.setEnabled(not is_rlc_mode)
        
        if is_rlc_mode:
            R_load = self.spin_r.value()
            if R_load < 0.1: R_load = 0.1
            I_load_line = V / R_load
            
            # Intersection
            idx_op = np.argmin(np.abs(I - I_load_line))
            V_op = V[idx_op]
            I_op = I[idx_op]
            self.curve_load.setData(V, I_load_line)
        else:
            V_op = self.scan_slider.value() / 100.0
            if V_op > Voc_act: V_op = Voc_act
            idx_op = (np.abs(V - V_op)).argmin()
            I_op = I[idx_op] if idx_op < len(I) else 0
            self.curve_load.setData([], [])

        P_op = V_op * I_op

        # Stats
        if len(P) > 0:
            idx_max = np.argmax(P)
            Pmp, Vmp, Imp = P[idx_max], V[idx_max], I[idx_max]
        else:
            Pmp, Vmp, Imp = 0, 0, 0

        FF = (Pmp / (Voc_act * Isc_act)) * 100 if (Voc_act*Isc_act) > 0 else 0
        Pin = G_avg * Area # Uses Average Irradiance
        Eff = (Pmp / Pin) * 100 if Pin > 0 else 0

        # Update GUI
        self.curve_i.setData(V, I)
        self.curve_p.setData(V, P)
        self.dot_i.setData([V_op], [I_op])
        self.dot_p.setData([V_op], [P_op])
        
        self.lcd_i.display(f"{I_op:.2f}")
        self.lcd_v.display(f"{V_op:.2f}")
        self.lcd_p.display(f"{P_op:.2f}")

        self.res_imp.setText(f"{Imp:.2f}")
        self.res_vmp.setText(f"{Vmp:.2f}")
        self.res_pmp.setText(f"{Pmp:.1f}")
        self.res_ff.setText(f"{FF:.2f}")
        self.res_eff.setText(f"{Eff:.2f}")
        
        self.p_view.setGeometry(self.plot.getViewBox().sceneBoundingRect())
        self.p_view.setYRange(0, np.max(P)*1.2 if np.max(P)>0 else 100)
        self.plot.setYRange(0, Isc_ref*1.2)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LabViewReplicaFourPanel()
    window.show()
    sys.exit(app.exec_())