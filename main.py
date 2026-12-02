import sys, sqlite3, random
import PyQt5.QtWidgets
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import *

# ==============================================================================
# DynamicPass - Auto-Rotating Graphical Password System (Changing Passwords)
# Author: Engin Uzunoğlu
# Concept: Users choose a fixed sequence of icons. The system dynamically
# generates random 1-character tokens for each icon every 120 seconds.
# Users never need to manually change their password. Includes a Security Trap step.
# ==============================================================================


class Pencere(PyQt5.QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.showMaximized()

    def init_ui(self):
        self.setWindowTitle("DynamicPass - Changing Passwords Concept Demo")
        self.saniye_ilk_baslangic = 0
        self.setGeometry(500, 100, 300, 200)

        # --- Concept Banner Header ---
        self.h_box_banner = PyQt5.QtWidgets.QHBoxLayout()
        self.etiket_baslik = PyQt5.QtWidgets.QLabel(
            "🔒 DynamicPass: Auto-Rotating Graphical Password System\n"
            "You never need to change your master password! Icons remain fixed while tokens rotate every 120 seconds."
        )
        self.etiket_baslik.setFont(QFont(None, 12))
        self.etiket_baslik.setAlignment(Qt.AlignCenter)
        self.etiket_baslik.setStyleSheet("background-color: #ebf5fb; color: #1a5276; padding: 10px; border-radius: 6px; font-weight: bold;")
        self.h_box_banner.addWidget(self.etiket_baslik)

        self.v_box_etiketler = PyQt5.QtWidgets.QVBoxLayout()
        self.v_box_yazilar = PyQt5.QtWidgets.QVBoxLayout()
        self.h_box_butonlar = PyQt5.QtWidgets.QHBoxLayout()
        self.h_box_girisler = PyQt5.QtWidgets.QHBoxLayout()
        self.v_box_tumu_alt = PyQt5.QtWidgets.QVBoxLayout()
        self.h_box_tumu_alt = PyQt5.QtWidgets.QHBoxLayout()

        # UI Labels in English
        self.etiket_tckimlik = PyQt5.QtWidgets.QLabel("Username")  # 1 (Formerly TC)
        self.etiket_parola = PyQt5.QtWidgets.QLabel("Dynamic Password")  # 2
        self.yazi_tckimlik = PyQt5.QtWidgets.QLineEdit()  # 3
        self.yazi_parola = PyQt5.QtWidgets.QLineEdit()  # 4
        self.yazi_parola.setEchoMode(PyQt5.QtWidgets.QLineEdit.Password)  # Mask password input
        self.yazi_tckimlik.setPlaceholderText("Enter username")
        self.yazi_parola.setPlaceholderText("Enter 4-character token sequence")

        self.buton_yeni_parola = PyQt5.QtWidgets.QPushButton("Set Password")  # 5
        self.buton_giris = PyQt5.QtWidgets.QPushButton("Login")  # 6
        self.buton_giris.setDisabled(1)
        self.buton_sayi_uret = PyQt5.QtWidgets.QPushButton("Generate Tokens")
        self.etiket_uyari = PyQt5.QtWidgets.QLabel()
        self.etiket_yazar = PyQt5.QtWidgets.QLabel("Engin Uzunoğlu | Changing Passwords Demo")
        self.etiket_sayac = PyQt5.QtWidgets.QLabel()
        self.etiket_sayac.setFont(QFont(None, 13))

        self.v_box_etiketler.addWidget(self.etiket_tckimlik)  # 1 ile 2 alt alta
        self.v_box_etiketler.addWidget(self.etiket_parola)
        self.v_box_yazilar.addWidget(self.yazi_tckimlik)  # 3 ile 4 alt alta
        self.v_box_yazilar.addWidget(self.yazi_parola)
        self.h_box_girisler.addLayout(self.v_box_etiketler)  # 1,2 ve 3,4 yan yana
        self.h_box_girisler.addLayout(self.v_box_yazilar)
        self.h_box_butonlar.addWidget(self.buton_yeni_parola)  # 5,6 yan yana
        self.h_box_butonlar.addWidget(self.buton_giris)
        self.h_box_etiket_sayac = PyQt5.QtWidgets.QHBoxLayout()
        self.h_box_etiket_sayac.addStretch()
        self.h_box_etiket_sayac.addWidget(self.etiket_sayac)

        self.v_box_tumu_alt.addLayout(self.h_box_banner)
        self.v_box_tumu_alt.addLayout(self.h_box_etiket_sayac)
        self.v_box_tumu_alt.addWidget(self.buton_sayi_uret)
        self.v_box_tumu_alt.addLayout(self.h_box_girisler)  # 1,2,3,4 ve 5,6 alt alta
        self.v_box_tumu_alt.addLayout(self.h_box_butonlar)
        self.v_box_tumu_alt.addWidget(self.etiket_uyari)

        self.h_box_tumu_alt.addStretch()  # tümü ortaya alınıp sağdan soldan sıkıştırılıyor.
        self.h_box_tumu_alt.addLayout(self.v_box_tumu_alt)
        self.h_box_tumu_alt.addStretch()

        self.v_box_tumu = PyQt5.QtWidgets.QVBoxLayout()
        self.ana_tablo()
        self.v_box_tumu.addLayout(self.v_box_ust)
        self.v_box_tumu.addStretch()
        self.v_box_tumu.addLayout(self.h_box_tumu_alt)
        self.v_box_tumu.addStretch()
        self.v_box_tumu.addWidget(self.etiket_yazar)
        self.setLayout(self.v_box_tumu)

        self.buton_sayi_uret.clicked.connect(self.sayi_uret)
        self.buton_yeni_parola.clicked.connect(self.parola_belirle)
        self.buton_giris.clicked.connect(self.parola_dogrulama)

    def sayac(self):
        self.sayac_say -= 1
        self.etiket_sayac.setText("Password tokens will refresh in {} seconds!".format(str(self.sayac_say)))
        if self.sayac_say < 1:
            self.sayi_uret()

    def parola_dogrulama(self):
        self.con = sqlite3.connect("veriler.db")
        self.cursor = self.con.cursor()

        # Check new 'users' table or legacy 'bilgi' table
        try:
            self.cursor.execute("select * from users where username=?", (self.yazi_tckimlik.text(),))
            data_raw = self.cursor.fetchall()
            if len(data_raw) != 0:
                # Map users table fields (first_name, last_name, username, password_sequence, is_blocked)
                data = [(data_raw[0][0], data_raw[0][1], data_raw[0][2], data_raw[0][3], data_raw[0][4])]
            else:
                self.cursor.execute("select * from bilgi where TC=?", (self.yazi_tckimlik.text(),))
                data = self.cursor.fetchall()
        except sqlite3.OperationalError:
            self.cursor.execute("select * from bilgi where TC=?", (self.yazi_tckimlik.text(),))
            data = self.cursor.fetchall()

        kontrol = 0
        if len(data) == 0:
            self.uyari("User not found!")
        elif str(data[0][4]) == "1":
            self.uyari("This user account is BLOCKED!")
        else:
            try:
                son = 5  # ComboBox la girilen şifre adeti (4 normal + 1 tuzak)
                data1 = (data[0][3])
                data1 = data1.strip("[")
                data1 = data1.strip("]")
                data1 = data1.split(",")
                k = 0
                data_iptal_secimi = data1[son - 1]
                data1.pop()

                # Security Trap Check: 5th item entered -> Block Account
                trap_index = int(data_iptal_secimi.strip(" ")) - 1
                trap_char = self.sayilar_1[trap_index] if trap_index < len(self.sayilar_1) else ""
                if trap_char and trap_char in self.yazi_parola.text():
                    try:
                        self.cursor.execute("Update users set is_blocked = 1 where username = ?", (self.yazi_tckimlik.text(),))
                    except sqlite3.OperationalError:
                        pass
                    self.cursor.execute("Update bilgi set Parola_Iptal = 1 where TC = ?", (self.yazi_tckimlik.text(),))
                    self.con.commit()
                    self.uyari(
                        "SECURITY ALERT: Trap token entered!\nAccount for {} has been BLOCKED.".format(data[0][0]))
                    kontrol = 1

                # Verify 4-character token sequence
                if kontrol == 0:
                    for i in data1:
                        i = int(i.strip(" "))
                        # 1 character per image check (k:k+1)
                        if self.sayilar_1[i - 1] != self.yazi_parola.text()[k:k + 1]:
                            self.uyari("Invalid Dynamic Password!")
                            kontrol = 1
                            break
                        k += 1

                    if kontrol == 0:
                        self.uyari("Login Successful! Welcome {}".format(data[0][0]))

            except IndexError:
                self.etiket_uyari.setText("Please fill in all fields!!!")

    def uyari(self, notu):
        self.etiket_uyari.setText(notu)
        self.etiket_uyari.setStyleSheet("font:20px;background-color:#0055ff;color:white;padding:5px;")

    def parola_belirle(self):
        self.close()
        self.parola_olustur = Parola(self)

    def sayi_uret(self):
        self.sayac_say = 120
        if self.saniye_ilk_baslangic == 0:
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.sayac)
            self.timer.start(1000)
            self.saniye_ilk_baslangic = 1
        self.buton_giris.setEnabled(1)
        self.sayilar_1 = []
        sayi_kontrol = []

        # Single character token pools (Digits, Letters, Symbols)
        sifre_karakterleri_1 = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]
        sifre_karakterleri_2 = ["q", "w", "e", "r", "t", "y", "u", "p", "a", "s", "d", "f", "g", "h", "j", "k", "z", "x", "c", "v", "b", "n", "m"]
        sifre_karakterleri_3 = ["Q", "W", "E", "R", "T", "Y", "U", "P", "A", "S", "D", "F", "G", "H", "J", "K", "Z", "X", "C", "V", "B", "N", "M"]
        sifre_karakterleri_4 = ["!", "+", "%", "&", "?", "*", "$", "@", "_", "#"]
        sifre_karakterleri = [sifre_karakterleri_1, sifre_karakterleri_2, sifre_karakterleri_3, sifre_karakterleri_4]

        # Generate 1 unique character token per image
        for i in self.sayilar:
            kutuya_yazilacak_sayi = ""
            for k in range(1, 20):
                kutuya_yazilacak_sayi = random.choice(random.choice(sifre_karakterleri))
                if sayi_kontrol.count(kutuya_yazilacak_sayi) == 0:
                    break
            sayi_kontrol.append(kutuya_yazilacak_sayi)
            i.setText(kutuya_yazilacak_sayi)

        for i in self.sayilar:
            i.setStyleSheet("font:25px;background-color:{}".format("#ffff7f"))

        for i in self.sayilar:
            self.sayilar_1.append(i.text())

    def ana_tablo(self):
        # 8 items grid table (4 items x 2 rows)
        sayac = 1
        self.sayilar = []
        self.etiketler = []
        self.etiket_resimler = []
        self.v_boxlar = []
        self.h_boxlar = []
        self.abc = ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]
        self.h_box_sira_1 = PyQt5.QtWidgets.QHBoxLayout()
        self.h_box_sira_2 = PyQt5.QtWidgets.QHBoxLayout()
        self.v_box_ust = PyQt5.QtWidgets.QVBoxLayout()

        for i in range(1, 3):
            for j in range(1, 5):
                self.a = QPixmap("resimler/{}.png".format(sayac))
                self.b = PyQt5.QtWidgets.QLabel()
                self.c = PyQt5.QtWidgets.QLabel()
                self.d = PyQt5.QtWidgets.QLabel()
                self.e = PyQt5.QtWidgets.QVBoxLayout()
                self.f = PyQt5.QtWidgets.QHBoxLayout()
                self.c.setText(self.abc[sayac - 1])
                self.c.setFont(QFont(None, 18))
                self.d.setPixmap(self.a)
                self.f.addWidget(self.c)
                self.f.addWidget(self.d)
                self.e.addWidget(self.b)
                self.e.addLayout(self.f)
                self.sayilar.append(self.b)
                self.etiketler.append(self.c)
                self.etiket_resimler.append(self.d)
                self.h_boxlar.append(self.f)
                if sayac <= 4:
                    self.h_box_sira_1.addLayout(self.e)
                else:
                    self.h_box_sira_2.addLayout(self.e)
                sayac += 1
        self.v_box_ust.addLayout(self.h_box_sira_1)
        self.v_box_ust.addLayout(self.h_box_sira_2)


class Parola(PyQt5.QtWidgets.QWidget):
    def __init__(self, giris):
        super().__init__()
        self.giris = giris
        self.init_ui()
        self.show()
        self.parola = []

    def init_ui(self):
        self.setWindowTitle("Set Password & Registration - DynamicPass")
        self.showMaximized()
        self.con = sqlite3.connect("veriler.db")
        self.cursor = self.con.cursor()
        self.cursor.execute("create table if not exists bilgi (Ad TEXT,Soyad TEXT,TC TEXT,Parola TEXT,Parola_Iptal INT)")
        self.cursor.execute("create table if not exists users (first_name TEXT,last_name TEXT,username TEXT PRIMARY KEY,password_sequence TEXT,is_blocked INTEGER DEFAULT 0)")

        self.onay_penceresi = PyQt5.QtWidgets.QWidget()
        self.h_box_combo = PyQt5.QtWidgets.QHBoxLayout()
        self.h_box_buton = PyQt5.QtWidgets.QHBoxLayout()
        self.v_box_tumu = PyQt5.QtWidgets.QVBoxLayout()
        self.combo_1 = PyQt5.QtWidgets.QComboBox()
        self.combo_2 = PyQt5.QtWidgets.QComboBox()
        self.combo_3 = PyQt5.QtWidgets.QComboBox()
        self.combo_4 = PyQt5.QtWidgets.QComboBox()
        self.combo_5 = PyQt5.QtWidgets.QComboBox()
        self.combo_1.setFont(QFont(None, 15))
        self.combo_2.setFont(QFont(None, 15))
        self.combo_3.setFont(QFont(None, 15))
        self.combo_4.setFont(QFont(None, 15))
        self.combo_5.setFont(QFont(None, 15))
        self.combo_5.setDisabled(1)
        self.combo_5.setStyleSheet("background-color: rgb(0, 0, 0);color: rgb(255, 0, 0);")
        self.buton_parola_onay = PyQt5.QtWidgets.QPushButton("CONFIRM")
        self.buton_cikis = PyQt5.QtWidgets.QPushButton("EXIT")
        self.etiket_uyari = PyQt5.QtWidgets.QLabel()
        self.combo()

        self.aciklama = PyQt5.QtWidgets.QLabel("Select 4 items for your password sequence. You can select the same items.")
        self.aciklama.setStyleSheet("font:18px;background-color:pink;padding:4px;")
        self.etiket_ad = PyQt5.QtWidgets.QLabel("FIRST NAME")
        self.etiket_soyad = PyQt5.QtWidgets.QLabel("LAST NAME")
        self.etiket_tc = PyQt5.QtWidgets.QLabel("USERNAME")
        self.etiket_aciklama = PyQt5.QtWidgets.QLabel("Enter First Name, Last Name and Username")
        self.etiket_aciklama.setStyleSheet("font:18px;background-color:pink;padding:4px;")
        self.etiket_secimler = PyQt5.QtWidgets.QLabel(
            "• Steps 1-4 form your true graphical password.\n"
            "• Step 5 is a SECURITY TRAP item. If anyone enters Step 5's token, the account will be BLOCKED!")
        self.etiket_secimler.setStyleSheet("font:15px;background-color:pink;padding:4px;")

        self.yazi_ad = PyQt5.QtWidgets.QLineEdit()
        self.yazi_soyad = PyQt5.QtWidgets.QLineEdit()
        self.yazi_tc = PyQt5.QtWidgets.QLineEdit()

        self.v_box_etiket = PyQt5.QtWidgets.QVBoxLayout()
        self.v_box_yazi = PyQt5.QtWidgets.QVBoxLayout()
        self.h_box_giris = PyQt5.QtWidgets.QHBoxLayout()
        self.v_box_etiket.addWidget(self.etiket_ad)
        self.v_box_etiket.addWidget(self.etiket_soyad)
        self.v_box_etiket.addWidget(self.etiket_tc)
        self.v_box_yazi.addWidget(self.yazi_ad)
        self.v_box_yazi.addWidget(self.yazi_soyad)
        self.v_box_yazi.addWidget(self.yazi_tc)
        self.h_box_giris.addStretch()
        self.h_box_giris.addLayout(self.v_box_etiket)
        self.h_box_giris.addLayout(self.v_box_yazi)
        self.h_box_giris.addStretch()
        self.ana_tablo()
        self.v_box_tumu.addLayout(self.v_box_ust)
        self.v_box_tumu.addWidget(self.etiket_aciklama)
        self.v_box_tumu.addLayout(self.h_box_giris)
        self.v_box_tumu.addWidget(self.aciklama)
        self.h_box_combo.addWidget(self.combo_1)
        self.h_box_combo.addWidget(self.combo_2)
        self.h_box_combo.addWidget(self.combo_3)
        self.h_box_combo.addWidget(self.combo_4)
        self.h_box_combo.addWidget(self.combo_5)
        self.combo_1.activated.connect(self.parola_secim)
        self.combo_2.activated.connect(self.parola_secim)
        self.combo_3.activated.connect(self.parola_secim)
        self.combo_4.activated.connect(self.parola_secim)
        self.v_box_tumu.addLayout(self.h_box_combo)
        self.v_box_tumu.addWidget(self.etiket_secimler)
        self.h_box_buton.addStretch()
        self.h_box_buton.addWidget(self.buton_cikis)
        self.h_box_buton.addWidget(self.buton_parola_onay)
        self.h_box_buton.addStretch()
        self.v_box_tumu.addWidget(self.etiket_uyari)
        self.v_box_tumu.addLayout(self.h_box_buton)
        self.v_box_tumu.addStretch()
        self.setLayout(self.v_box_tumu)
        self.buton_cikis.clicked.connect(self.butona_basildi)
        self.buton_parola_onay.clicked.connect(self.butona_basildi)

    def butona_basildi(self):
        sender = self.sender()
        if sender.text() == "EXIT":
            self.close()
            self.giris.show()
        if sender.text() == "CONFIRM":
            if self.yazi_tc.text() != "" and self.yazi_ad.text() != "" and self.yazi_soyad.text() != "" and self.combo_1.currentIndex() != 0 and self.combo_2.currentIndex() != 0 and self.combo_3.currentIndex() != 0 and self.combo_4.currentIndex() != 0 and self.combo_5.currentIndex() != 0:
                self.cursor.execute("select * from bilgi where TC =?", (self.yazi_tc.text(),))
                data = self.cursor.fetchall()
                if len(data) == 0:
                    self.parola.append(self.parola_1)
                    self.parola.append(self.parola_2)
                    self.parola.append(self.parola_3)
                    self.parola.append(self.parola_4)
                    self.parola.append(self.parola_5)

                    # Save to both legacy and new schema tables
                    self.cursor.execute("insert into bilgi values(?,?,?,?,?)", (
                        self.yazi_ad.text(), self.yazi_soyad.text(), self.yazi_tc.text(), str(self.parola), "0"))
                    try:
                        self.cursor.execute("insert into users values(?,?,?,?,0)", (
                            self.yazi_ad.text(), self.yazi_soyad.text(), self.yazi_tc.text(), str(self.parola)))
                    except sqlite3.OperationalError:
                        pass
                    self.con.commit()
                    self.onay_penceresi_ekrani()
                else:
                    self.etiket_uyari.setText("A password already exists for this username!")
            else:
                self.etiket_uyari.setText("Please fill in all fields!")

    def onay_penceresi_ekrani(self):
        self.onay_penceresi.setGeometry(500, 250, 400, 200)
        self.etiket_bilgi = PyQt5.QtWidgets.QLabel()
        self.etiket_bilgi_2 = PyQt5.QtWidgets.QLabel(
            "Congratulations! Your password has been set.\n"
            "You will be redirected to the login screen.\n"
            "Enter the dynamic tokens on your selected icons sequentially into the password field.\n"
            "Step 5 is a security trap item; entering its token will BLOCK the account!")
        self.v_box_onay_penceresi = PyQt5.QtWidgets.QVBoxLayout()
        self.h_box_resimler = PyQt5.QtWidgets.QHBoxLayout()
        self.etiket_resim_1 = PyQt5.QtWidgets.QLabel()
        self.etiket_resim_2 = PyQt5.QtWidgets.QLabel()
        self.etiket_resim_3 = PyQt5.QtWidgets.QLabel()
        self.etiket_resim_4 = PyQt5.QtWidgets.QLabel()
        self.etiket_resim_5 = PyQt5.QtWidgets.QLabel()
        self.tamam_buton = PyQt5.QtWidgets.QPushButton("OK")
        self.h_box_resimler.addWidget(self.etiket_resim_1)
        self.h_box_resimler.addWidget(self.etiket_resim_2)
        self.h_box_resimler.addWidget(self.etiket_resim_3)
        self.h_box_resimler.addWidget(self.etiket_resim_4)
        self.h_box_resimler.addWidget(self.etiket_resim_5)
        self.v_box_onay_penceresi.addLayout(self.h_box_resimler)
        self.v_box_onay_penceresi.addWidget(self.etiket_bilgi)
        self.v_box_onay_penceresi.addWidget(self.etiket_bilgi_2)
        self.v_box_onay_penceresi.addWidget(self.tamam_buton, -5)
        self.parola_resim_1 = QPixmap("resimler/{}.png".format(self.parola_1))
        self.parola_resim_2 = QPixmap("resimler/{}.png".format(self.parola_2))
        self.parola_resim_3 = QPixmap("resimler/{}.png".format(self.parola_3))
        self.parola_resim_4 = QPixmap("resimler/{}.png".format(self.parola_4))
        self.parola_resim_5 = QPixmap("resimler/{}.png".format(self.parola_5))
        self.etiket_resim_1.setPixmap(self.parola_resim_1)
        self.etiket_resim_2.setPixmap(self.parola_resim_2)
        self.etiket_resim_3.setPixmap(self.parola_resim_3)
        self.etiket_resim_4.setPixmap(self.parola_resim_4)
        self.etiket_resim_5.setPixmap(self.parola_resim_5)
        self.etiket_resim_5.setStyleSheet("border: 5px solid red;")
        self.onay_penceresi.setLayout(self.v_box_onay_penceresi)
        self.etiket_bilgi.setText(
            self.combo_1.currentText() + "   " + self.combo_2.currentText() + "   " + self.combo_3.currentText() + "   " + self.combo_4.currentText() + "   " + self.combo_5.currentText())
        self.onay_penceresi.show()
        self.tamam_buton.clicked.connect(self.tamam_buton_fonk)

    def tamam_buton_fonk(self):
        self.onay_penceresi.close()
        self.close()
        self.giris.show()

    def parola_secim(self):
        self.parola_1 = self.combo_1.currentIndex()
        self.parola_2 = self.combo_2.currentIndex()
        self.parola_3 = self.combo_3.currentIndex()
        self.parola_4 = self.combo_4.currentIndex()
        self.parola_5 = self.combo_5.currentIndex()
        if self.parola_1 * self.parola_2 * self.parola_3 * self.parola_4 != 0:
            self.combo_5.addItems(self.secim_listesi)
            self.combo_5.setDisabled(0)
            self.combo_5.model().item(self.parola_1).setEnabled(False)
            self.combo_5.model().item(self.parola_2).setEnabled(False)
            self.combo_5.model().item(self.parola_3).setEnabled(False)
            self.combo_5.model().item(self.parola_4).setEnabled(False)
            self.combo_1.setDisabled(1)
            self.combo_2.setDisabled(1)
            self.combo_3.setDisabled(1)
            self.combo_4.setDisabled(1)
            self.combo_5.activated.connect(self.parola_secim)

    def combo(self):
        # 8 items selection pool
        self.secim_listesi = ["Select Item", "A1-Microphone", "A2-Key", "A3-Scale", "A4-Egg", "A5-Chef",
                              "A6-Factory", "A7-Snake", "A8-Bag"]
        self.combo_1.addItems(self.secim_listesi)
        self.combo_2.addItems(self.secim_listesi)
        self.combo_3.addItems(self.secim_listesi)
        self.combo_4.addItems(self.secim_listesi)

    def ana_tablo(self):
        # 8 items grid table preview
        sayac = 1
        self.h_box_sira_1 = PyQt5.QtWidgets.QHBoxLayout()
        self.h_box_sira_2 = PyQt5.QtWidgets.QHBoxLayout()
        self.v_box_ust = PyQt5.QtWidgets.QVBoxLayout()

        for i in range(1, 3):
            for j in range(1, 5):
                self.a = QPixmap("resimler/{}.png".format(sayac))
                self.c = PyQt5.QtWidgets.QLabel()
                self.d = PyQt5.QtWidgets.QLabel()
                self.f = PyQt5.QtWidgets.QHBoxLayout()
                self.c.setText(self.giris.abc[sayac - 1])
                self.c.setFont(QFont(None, 18))
                self.d.setPixmap(self.a)
                self.f.addWidget(self.c)
                self.f.addWidget(self.d)
                if sayac <= 4:
                    self.h_box_sira_1.addLayout(self.f)
                else:
                    self.h_box_sira_2.addLayout(self.f)
                sayac += 1
        self.v_box_ust.addLayout(self.h_box_sira_1)
        self.v_box_ust.addLayout(self.h_box_sira_2)


app = PyQt5.QtWidgets.QApplication(sys.argv)
pencere = Pencere()
sys.exit(app.exec_())
