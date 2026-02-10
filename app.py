import cv2
from pyzbar.pyzbar import decode
import sqlite3
import tkinter as tk
from tkinter import font as tkfont
from datetime import datetime
import threading
import time


class ExamRoomScanner:
    """Main application: scans barcode → looks up student → displays exam info."""

    def __init__(self):
        # ════════════════════════════════════════════
        #                WINDOW SETUP
        # ════════════════════════════════════════════
        self.root = tk.Tk()
        self.root.title("Exam Room Finder")
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="#0a0a2e")

        # Press ESC to exit fullscreen, Q to quit
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))
        self.root.bind("q", lambda e: self.on_close())

        # ════════════════════════════════════════════
        #                   FONTS
        # ════════════════════════════════════════════
        self.title_font = tkfont.Font(family="Helvetica", size=42, weight="bold")
        self.name_font = tkfont.Font(family="Helvetica", size=52, weight="bold")
        self.info_font = tkfont.Font(family="Helvetica", size=28)
        self.label_font = tkfont.Font(family="Helvetica", size=18)
        self.status_font = tkfont.Font(family="Helvetica", size=26)
        self.room_font = tkfont.Font(family="Helvetica", size=64, weight="bold")

        # ════════════════════════════════════════════
        #                  HEADER
        # ════════════════════════════════════════════
        header = tk.Frame(self.root, bg="#1a1a4e", pady=20)
        header.pack(fill="x")

        tk.Label(
            header,
            text="EXAM ROOM FINDER",
            font=self.title_font,
            fg="#00d4ff",
            bg="#1a1a4e",
        ).pack()

        tk.Label(
            header,
            text="Scan your ID card barcode to find your examination room",
            font=self.label_font,
            fg="#888888",
            bg="#1a1a4e",
        ).pack()

        # ════════════════════════════════════════════
        #              MAIN CONTENT AREA
        # ════════════════════════════════════════════
        self.content = tk.Frame(self.root, bg="#0a0a2e")
        self.content.pack(expand=True, fill="both", padx=50, pady=20)

        # ── Status message ──
        self.status_label = tk.Label(
            self.content,
            text="WAITING FOR SCAN...",
            font=self.status_font,
            fg="#ffcc00",
            bg="#0a0a2e",
        )
        self.status_label.pack(pady=(30, 10))

        # ── Animated dots ──
        self.dots_label = tk.Label(
            self.content,
            text="Hold your ID card barcode in front of the camera",
            font=self.label_font,
            fg="#555555",
            bg="#0a0a2e",
        )
        self.dots_label.pack(pady=(0, 20))

        # ════════════════════════════════════════════
        #        RESULT CARD (hidden initially)
        # ════════════════════════════════════════════
        self.result_frame = tk.Frame(
            self.content,
            bg="#12123a",
            highlightbackground="#00d4ff",
            highlightthickness=3,
            padx=50,
            pady=30,
        )

        # Student name (big)
        self.name_label = tk.Label(
            self.result_frame, text="", font=self.name_font, fg="white", bg="#12123a"
        )
        self.name_label.pack(pady=(0, 5))

        # Student ID + Department
        self.id_label = tk.Label(
            self.result_frame, text="", font=self.label_font, fg="#aaaaaa", bg="#12123a"
        )
        self.id_label.pack(pady=(0, 20))

        # ── ROOM NUMBER (biggest, most prominent) ──
        room_highlight = tk.Frame(self.result_frame, bg="#00d4ff", padx=4, pady=4)
        room_highlight.pack(pady=10)
        room_inner = tk.Frame(room_highlight, bg="#0a0a4e", padx=40, pady=15)
        room_inner.pack()

        tk.Label(
            room_inner,
            text="YOUR EXAM ROOM",
            font=self.label_font,
            fg="#00d4ff",
            bg="#0a0a4e",
        ).pack()

        self.room_label = tk.Label(
            room_inner, text="", font=self.room_font, fg="white", bg="#0a0a4e"
        )
        self.room_label.pack()

        # ── Details grid ──
        self.details_frame = tk.Frame(self.result_frame, bg="#12123a")
        self.details_frame.pack(pady=20)

        self.info_labels = {}
        fields = [
            ("Subject", "subject"),
            ("Seat", "seat"),
            ("Date", "date"),
            ("Time", "time"),
        ]

        for i, (display_name, key) in enumerate(fields):
            col = i
            cell = tk.Frame(self.details_frame, bg="#1a1a4e", padx=25, pady=15)
            cell.grid(row=0, column=col, padx=8, pady=5, sticky="nsew")

            tk.Label(
                cell, text=display_name, font=self.label_font, fg="#00d4ff", bg="#1a1a4e"
            ).pack(anchor="w")

            self.info_labels[key] = tk.Label(
                cell, text="", font=self.info_font, fg="white", bg="#1a1a4e"
            )
            self.info_labels[key].pack(anchor="w")

        # ════════════════════════════════════════════
        #           NOT FOUND FRAME (hidden)
        # ════════════════════════════════════════════
        self.not_found_frame = tk.Frame(self.content, bg="#0a0a2e")

        self.not_found_label = tk.Label(
            self.not_found_frame,
            text="",
            font=self.info_font,
            fg="#ff4444",
            bg="#0a0a2e",
        )
        self.not_found_label.pack(pady=10)

        tk.Label(
            self.not_found_frame,
            text="Please visit the administration desk for help",
            font=self.label_font,
            fg="#888888",
            bg="#0a0a2e",
        ).pack()

        # ════════════════════════════════════════════
        #                  FOOTER
        # ════════════════════════════════════════════
        footer = tk.Frame(self.root, bg="#1a1a4e", pady=10)
        footer.pack(fill="x", side="bottom")

        self.clock_label = tk.Label(
            footer, text="", font=self.label_font, fg="#666666", bg="#1a1a4e"
        )
        self.clock_label.pack(side="right", padx=20)

        tk.Label(
            footer,
            text="Press ESC to toggle fullscreen  |  Press Q to quit",
            font=tkfont.Font(family="Helvetica", size=12),
            fg="#444444",
            bg="#1a1a4e",
        ).pack(side="left", padx=20)

        # ════════════════════════════════════════════
        #               APP STATE
        # ════════════════════════════════════════════
        self.last_scanned = None
        self.last_scan_time = 0
        self.scan_cooldown = 4  # seconds before same ID can re-scan
        self.running = True

        # ════════════════════════════════════════════
        #             START EVERYTHING
        # ════════════════════════════════════════════
        self.update_clock()
        threading.Thread(target=self.scanner_loop, daemon=True).start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    # ────────────────────────────────────────────
    #             DATABASE LOOKUP
    # ────────────────────────────────────────────
    def lookup_student(self, student_id):
        """Look up a student by their barcode ID."""
        try:
            conn = sqlite3.connect("exam_system.db")
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM students WHERE student_id = ?", (student_id,)
            )
            result = cursor.fetchone()
            conn.close()
            return result
        except Exception as e:
            print(f"❌ Database error: {e}")
            return None

    # ────────────────────────────────────────────
    #           DISPLAY: STUDENT FOUND
    # ────────────────────────────────────────────
    def display_result(self, student_data):
        """Show the student's exam information on screen."""
        sid, name, dept, subject, room, seat, date, exam_time = student_data

        # Hide not-found, show result
        self.not_found_frame.pack_forget()

        # Update status
        self.status_label.config(text="STUDENT FOUND", fg="#00ff88")
        self.dots_label.config(text="")

        # Update student info
        self.name_label.config(text=name.upper())
        self.id_label.config(text=f"{sid}  •  {dept}")

        # Room (biggest element)
        self.room_label.config(text=room)

        # Details
        self.info_labels["subject"].config(text=subject)
        self.info_labels["seat"].config(text=seat)
        self.info_labels["date"].config(text=date)
        self.info_labels["time"].config(text=exam_time)

        # Show the card
        self.result_frame.pack(expand=True)

        # Auto-reset after 8 seconds
        self.root.after(8000, self.reset_display)

    # ────────────────────────────────────────────
    #          DISPLAY: STUDENT NOT FOUND
    # ────────────────────────────────────────────
    def display_not_found(self, barcode_data):
        """Show error when barcode isn't in the database."""
        self.result_frame.pack_forget()

        self.status_label.config(text="STUDENT NOT FOUND", fg="#ff4444")
        self.dots_label.config(text="")

        self.not_found_label.config(
            text=f"Scanned ID: {barcode_data} — No record found"
        )
        self.not_found_frame.pack(pady=20)

        self.root.after(5000, self.reset_display)

    # ────────────────────────────────────────────
    #             RESET TO IDLE STATE
    # ────────────────────────────────────────────
    def reset_display(self):
        """Return to the 'waiting for scan' state."""
        self.status_label.config(text="WAITING FOR SCAN...", fg="#ffcc00")
        self.dots_label.config(
            text="Hold your ID card barcode in front of the camera"
        )
        self.result_frame.pack_forget()
        self.not_found_frame.pack_forget()

    # ────────────────────────────────────────────
    #       BARCODE SCANNER (background thread)
    # ────────────────────────────────────────────
    def scanner_loop(self):
        """Continuously capture webcam frames and decode barcodes."""
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("❌ ERROR: Cannot access webcam!")
            print("   Make sure your webcam is connected and not used by another app.")
            self.root.after(
                0,
                lambda: self.status_label.config(
                    text="ERROR: Cannot access webcam!", fg="#ff4444"
                ),
            )
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        print("📷 Webcam started. Ready to scan barcodes...")

        while self.running:
            ret, frame = cap.read()
            if not ret:
                continue

            # Decode any barcodes in the frame
            barcodes = decode(frame)

            for barcode in barcodes:
                barcode_data = barcode.data.decode("utf-8").strip()
                current_time = time.time()

                # Cooldown check
                if (
                    barcode_data == self.last_scanned
                    and (current_time - self.last_scan_time) < self.scan_cooldown
                ):
                    continue

                # New scan!
                self.last_scanned = barcode_data
                self.last_scan_time = current_time

                print(f"📖 Scanned barcode: {barcode_data}")

                # Look up in database
                student = self.lookup_student(barcode_data)

                if student:
                    print(f"   ✅ Found: {student[1]} → {student[4]}")
                    self.root.after(0, self.display_result, student)
                else:
                    print(f"   ❌ Not found in database")
                    self.root.after(0, self.display_not_found, barcode_data)

            time.sleep(0.03)  # ~30 FPS

        cap.release()
        print("📷 Webcam released.")

    # ────────────────────────────────────────────
    #                LIVE CLOCK
    # ────────────────────────────────────────────
    def update_clock(self):
        """Update the footer clock every second."""
        now = datetime.now().strftime("%A, %B %d, %Y  •  %I:%M:%S %p")
        self.clock_label.config(text=now)
        self.root.after(3000, self.update_clock)

    # ────────────────────────────────────────────
    #               CLEAN EXIT
    # ────────────────────────────────────────────
    def on_close(self):
        """Stop scanner thread and close app."""
        print("👋 Shutting down...")
        self.running = False
        self.root.destroy()


# ════════════════════════════════════════════════
#                  RUN THE APP
# ════════════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 50)
    print("  EXAM ROOM FINDER")
    print("  Starting application...")
    print("=" * 50)
    ExamRoomScanner()