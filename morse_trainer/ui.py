import random, string
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QMainWindow,QWidget,QHBoxLayout,QVBoxLayout,QLabel,QPushButton,
    QListWidget,QStackedWidget,QFrame,QComboBox,QSpinBox,QSlider,QLineEdit,QTextEdit,
    QMessageBox,QFileDialog,QTableWidget,QTableWidgetItem,QFormLayout,QGroupBox)
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtCore import QUrl
from .morse import MORSE, encode
from .audio import make_audio, export_wav, export_mp3
from .storage import connect
import tempfile, wave

STYLE = '''
QMainWindow,QWidget { background:#18251d; color:#e8e4d3; font-family:"Segoe UI"; font-size:10pt; }
QFrame#Sidebar { background:#101a14; border-right:2px solid #8b7847; }
QLabel#Brand { color:#d8c38a; font-size:21pt; font-weight:800; letter-spacing:2px; }
QLabel#Sub { color:#9fae9d; }
QPushButton { background:#354b39; color:#f1e8ce; border:1px solid #8b7847; border-radius:5px; padding:9px 13px; }
QPushButton:hover { background:#49634a; }
QPushButton:pressed { background:#253829; }
QLineEdit,QTextEdit,QComboBox,QSpinBox,QTableWidget { background:#202f25; color:#fff2d4; border:1px solid #697c61; padding:6px; selection-background-color:#8b7847; }
QGroupBox { border:1px solid #8b7847; margin-top:12px; padding:10px; font-weight:bold; }
QGroupBox::title { subcontrol-origin:margin; left:10px; color:#d8c38a; }
QListWidget { background:#101a14; border:0; }
QListWidget::item { padding:13px; }
QListWidget::item:selected { background:#465d43; border-left:3px solid #d0b36c; }
'''

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MORSE TRAINER V1.0")
        self.resize(1440, 900)
        self.db = connect()
        self.samples = None
        self.sr = 22050
        root=QWidget(); self.setCentralWidget(root); outer=QHBoxLayout(root); outer.setContentsMargins(0,0,0,0)
        side=QFrame(); side.setObjectName("Sidebar"); side.setFixedWidth(245); sl=QVBoxLayout(side)
        brand=QLabel("MORSE\nTRAINER"); brand.setObjectName("Brand"); sl.addWidget(brand)
        sub=QLabel("SIGNAL TRAINING SYSTEM"); sub.setObjectName("Sub"); sl.addWidget(sub)
        self.nav=QListWidget()
        self.pages=["TỔNG QUAN","HỌC MORSE","HUẤN LUYỆN","THU BẢN ĐIỆN","KIỂM TRA","HỌC VIÊN","THỐNG KÊ","CÀI ĐẶT"]
        self.nav.addItems(self.pages); self.nav.setCurrentRow(0); sl.addWidget(self.nav,1)
        sl.addWidget(QLabel("OFFLINE • PORTABLE • V1.0"))
        outer.addWidget(side)
        self.stack=QStackedWidget(); outer.addWidget(self.stack,1)
        for builder in [self.dashboard,self.lesson,self.training,self.receiving,self.exam,self.students,self.stats,self.settings]:
            self.stack.addWidget(builder())
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)

    def page(self,title,desc):
        w=QWidget(); l=QVBoxLayout(w)
        h=QLabel(title); h.setStyleSheet("font-size:22pt;font-weight:800;color:#d8c38a;")
        l.addWidget(h); d=QLabel(desc); d.setStyleSheet("color:#aeb9a6;"); l.addWidget(d)
        return w,l

    def dashboard(self):
        w,l=self.page("TRUNG TÂM HUẤN LUYỆN","Bảng điều hành MORSE TRAINER")
        l.addSpacing(25)
        for title,desc in [("HUẤN LUYỆN","Luyện nghe và thu bản điện theo C/P"),("GIÁO TRÌNH","Koch • Farnsworth • Morse quốc tế"),("QUẢN LÝ","Học viên • lớp học • kết quả"),("DỮ LIỆU","Lưu cục bộ trên máy tính")]:
            g=QGroupBox(title); v=QVBoxLayout(g); v.addWidget(QLabel(desc)); l.addWidget(g)
        l.addStretch(); return w

    def lesson(self):
        w,l=self.page("GIÁO TRÌNH MORSE","Bảng mã quốc tế và lộ trình học")
        table=QTableWidget(0,2); table.setHorizontalHeaderLabels(["Ký tự","Mã Morse"])
        for ch,code in MORSE.items():
            r=table.rowCount(); table.insertRow(r); table.setItem(r,0,QTableWidgetItem(ch)); table.setItem(r,1,QTableWidgetItem(code))
        table.horizontalHeader().setStretchLastSection(True); l.addWidget(table); return w

    def training(self):
        w,l=self.page("HUẤN LUYỆN","Tạo tín hiệu nghe thử theo tốc độ C/P")
        self.add_generator_controls(l); return w

    def add_generator_controls(self,l):
        form=QFormLayout()
        self.mode=QComboBox(); self.mode.addItems(["Thu số tắt (chờ quy ước)","Thu số dài","Thu chữ","Thu tạp"])
        self.cp=QSpinBox(); self.cp.setRange(1,500); self.cp.setValue(60); self.cp.setSuffix(" C/P")
        self.tone=QSpinBox(); self.tone.setRange(300,1000); self.tone.setValue(650); self.tone.setSuffix(" Hz")
        self.noise=QComboBox(); self.noise.addItems(["Không","Ít","Vừa","Nhiều"])
        self.count=QSpinBox(); self.count.setRange(1,1000); self.count.setValue(50); self.count.setSuffix(" ký tự")
        form.addRow("Chế độ",self.mode); form.addRow("Tốc độ",self.cp); form.addRow("Tần số",self.tone); form.addRow("Tạp nhiễu",self.noise); form.addRow("Số ký tự",self.count)
        box=QGroupBox("THAM SỐ PHÁT"); box.setLayout(form); l.addWidget(box)
        row=QHBoxLayout()
        for label,fn in [("TẠO BẢN ĐIỆN",self.generate),("PHÁT",self.play),("XUẤT MP3",self.save_mp3),("XUẤT WAV",self.save_wav)]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        l.addLayout(row)
        self.source=QLineEdit(); self.source.setPlaceholderText("Nội dung bản điện sẽ xuất hiện tại đây...")
        l.addWidget(QLabel("BẢN ĐIỆN / ĐÁP ÁN")); l.addWidget(self.source)
        self.answer=QLineEdit(); self.answer.setPlaceholderText("Nhập nội dung bạn nghe được...")
        l.addWidget(QLabel("NỘI DUNG THU")); l.addWidget(self.answer)
        b=QPushButton("CHẤM ĐIỂM"); b.clicked.connect(self.score); l.addWidget(b)
        self.result=QLabel("Chưa có kết quả."); self.result.setStyleSheet("font-size:15pt;color:#d8c38a;"); l.addWidget(self.result)
        l.addStretch()

    def receiving(self):
        w,l=self.page("THU BẢN ĐIỆN","Bốn chế độ thu – tốc độ C/P")
        self.add_generator_controls(l); return w

    def generate(self):
        mode=self.mode.currentText()
        if mode.startswith("Thu số tắt"):
            QMessageBox.information(self,"Chưa cấu hình","Chế độ Thu số tắt sẽ được kích hoạt khi bạn cung cấp quy ước.")
            return
        n=self.count.value()
        if mode=="Thu số dài": alphabet=string.digits
        elif mode=="Thu chữ": alphabet=string.ascii_uppercase
        else: alphabet=string.ascii_uppercase+string.digits
        self.generated=" ".join("".join(random.choice(alphabet) for _ in range(5)) for _ in range(max(1,(n+4)//5)))
        self.source.setText(self.generated)
        self.samples,self.sr=make_audio(self.generated,self.cp.value(),self.tone.value(),0.65,self.noise.currentText())

    def play(self):
        if self.samples is None: self.generate()
        if self.samples is None:return
        import sounddevice as sd
        sd.play(self.samples,self.sr)

    def save_mp3(self):
        if self.samples is None:self.generate()
        if self.samples is None:return
        path,_=QFileDialog.getSaveFileName(self,"Lưu MP3","ban-dien.mp3","MP3 (*.mp3)")
        if path:
            try: export_mp3(path,self.samples,self.sr); QMessageBox.information(self,"Hoàn tất","Đã xuất MP3.")
            except Exception as e: QMessageBox.warning(self,"Lỗi MP3",str(e))

    def save_wav(self):
        if self.samples is None:self.generate()
        if self.samples is None:return
        path,_=QFileDialog.getSaveFileName(self,"Lưu WAV","ban-dien.wav","WAV (*.wav)")
        if path: export_wav(path,self.samples,self.sr)

    def score(self):
        expected=getattr(self,"generated","").replace(" ","").upper()
        actual=self.answer.text().replace(" ","").upper()
        if not expected:return
        correct=sum(a==b for a,b in zip(expected,actual))
        total=max(len(expected),len(actual))
        accuracy=100*correct/total if total else 0
        self.result.setText(f"ĐÚNG {correct}/{total}  •  CHÍNH XÁC {accuracy:.1f}%")
        self.db.execute("INSERT INTO sessions(mode,cp,total,correct,accuracy) VALUES(?,?,?,?,?)",
                        (self.mode.currentText(),self.cp.value(),total,correct,accuracy)); self.db.commit()

    def exam(self):
        w,l=self.page("KIỂM TRA","Khu vực bài thi – sẽ mở rộng ở các bản tiếp theo")
        l.addWidget(QLabel("V1 nền tảng: tạo bản điện, nhập đáp án và chấm điểm trong mục Thu bản điện."))
        l.addStretch(); return w

    def students(self):
        w,l=self.page("QUẢN LÝ HỌC VIÊN","Danh sách học viên lưu cục bộ")
        form=QHBoxLayout(); self.student_name=QLineEdit(); self.student_name.setPlaceholderText("Họ tên học viên")
        self.class_name=QLineEdit(); self.class_name.setPlaceholderText("Lớp")
        b=QPushButton("THÊM HỌC VIÊN"); b.clicked.connect(self.add_student)
        form.addWidget(self.student_name); form.addWidget(self.class_name); form.addWidget(b); l.addLayout(form)
        self.student_table=QTableWidget(0,3); self.student_table.setHorizontalHeaderLabels(["ID","Họ tên","Lớp"])
        self.student_table.horizontalHeader().setStretchLastSection(True); l.addWidget(self.student_table); self.refresh_students()
        return w

    def add_student(self):
        name=self.student_name.text().strip()
        if not name:return
        self.db.execute("INSERT INTO students(name,class_name) VALUES(?,?)",(name,self.class_name.text().strip())); self.db.commit()
        self.student_name.clear(); self.class_name.clear(); self.refresh_students()

    def refresh_students(self):
        if not hasattr(self,"student_table"):return
        rows=self.db.execute("SELECT id,name,class_name FROM students ORDER BY id DESC").fetchall()
        self.student_table.setRowCount(0)
        for row in rows:
            r=self.student_table.rowCount(); self.student_table.insertRow(r)
            for c,v in enumerate(row): self.student_table.setItem(r,c,QTableWidgetItem(str(v)))

    def stats(self):
        w,l=self.page("THỐNG KÊ","Tổng hợp các phiên luyện tập đã lưu")
        rows=self.db.execute("SELECT COUNT(*),COALESCE(AVG(accuracy),0),COALESCE(MAX(cp),0) FROM sessions").fetchone()
        for label,val in zip(["Số phiên luyện","Độ chính xác trung bình","Tốc độ cao nhất đã chọn"],[rows[0],f"{rows[1]:.1f}%",f"{rows[2]} C/P"]):
            g=QGroupBox(label); v=QVBoxLayout(g); v.addWidget(QLabel(str(val))); l.addWidget(g)
        l.addStretch(); return w

    def settings(self):
        w,l=self.page("CÀI ĐẶT","Thiết lập và dữ liệu")
        l.addWidget(QLabel("Dữ liệu được lưu trong thư mục data cạnh ứng dụng portable. Hãy sao lưu thư mục này khi cập nhật."))
        l.addStretch(); return w
