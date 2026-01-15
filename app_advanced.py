import tkinter as tk
from tkinter import ttk, messagebox
import json, os, uuid, subprocess, platform, textwrap
from datetime import datetime
from fpdf import FPDF

# -----------------------
# Files & storage
# -----------------------
QUESTIONS_FILE = "questions.json"
USERS_FILE = "users.json"
PROGRESS_FILE = "progress.json"
CERT_DIR = "certificates"

if not os.path.exists(CERT_DIR):
    os.makedirs(CERT_DIR)

SUBJECTS = ["C", "C++", "Java", "Python", "Full Stack Development", "UI/UX", "Power BI"]

# Shuttle Soft Blue theme
BG = "#E8F0FE"
PANEL = "#FFFFFF"
CARD = "#F9FBFF"
BTN_A = "#9CC4FF"
BTN_B = "#6FA8FF"
TEXT = "#1E2A3A"
MUTED = "#6C7A89"

# -----------------------
# JSON helpers
# -----------------------
def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def ensure_files(questions_override=False):
    if not os.path.exists(USERS_FILE):
        save_json(USERS_FILE, {})
    if not os.path.exists(PROGRESS_FILE):
        save_json(PROGRESS_FILE, {})
    if questions_override or not os.path.exists(QUESTIONS_FILE):
        save_json(QUESTIONS_FILE, generate_all_courses())

# -----------------------
# Course generator
# -----------------------
def long_paragraphs(*items):
    return "\n\n".join(textwrap.fill(i, width=100) for i in items)

def make_chapter_text(subject, chapter_index, chapter_title):
    intro = f"{chapter_title}\n\nThis lesson dives into {chapter_title.lower()} for {subject}."
    concept = f"Concepts & Explanation:\nDetailed explanation of {chapter_title.lower()}."
    example = f"Example:\nIllustrative example for {chapter_title.lower()}."
    mini_task = "Mini Task:\n1) Solve the exercise. 2) Modify example."
    tips = "Tips & Common Mistakes:\n- Pay attention to syntax.\n- Test small snippets."
    full = long_paragraphs(intro, concept, example, mini_task, tips)
    return full + "\n\nKey Points:\n- Practice examples carefully."

def sample_quiz_questions(subject, chapter_index):
    return [
        {
            "question": f"In {subject} chapter {chapter_index}, which statement is true?",
            "options": ["Always", "Depends", "Never", "Sometimes"],
            "answer": "Depends",
            "explanation": "Concepts depend on context."
        },
        {
            "question": f"A common pitfall in chapter {chapter_index} is:",
            "options": ["None", "Off-by-one errors", "Syntax", "Network failure"],
            "answer": "Off-by-one errors",
            "explanation": "Indexing often causes off-by-one errors."
        },
        {
            "question": f"For practice in chapter {chapter_index}, what should you do first?",
            "options": ["Read docs", "Copy code", "Ignore", "Delete"],
            "answer": "Read docs",
            "explanation": "Always start by reading documentation."
        }
    ]

def generate_course(subject):
    chapters = {}
    for i in range(1, 11):
        title = f"Chapter {i}: " + {
            1: "Introduction and Setup",
            2: "Core Concepts",
            3: "Data Types & Structures",
            4: "Control Flow & Logic",
            5: "Functions & Modules",
            6: "Advanced Patterns",
            7: "Error Handling & Testing",
            8: "Performance & Optimization",
            9: "Project: Mini Example",
            10: "Summary & Next Steps"
        }[i]
        chapters[title] = {"lesson": make_chapter_text(subject, i, title), "quiz": sample_quiz_questions(subject, i)}
    return {"chapters": chapters}

def generate_all_courses():
    return {s: generate_course(s) for s in SUBJECTS}

# -----------------------
# Certificate
# -----------------------
def determine_badge(pct):
    return "Expert" if pct >= 85 else "Intermediate" if pct >= 60 else "Beginner"

def generate_certificate(username, subject, score, total):
    pct = int((score/total)*100) if total else 0
    cert_id = str(uuid.uuid4()).split("-")[0].upper()
    fname = os.path.join(CERT_DIR, f"{username}_{subject}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    W, H = pdf.w, pdf.h

    # White background
    pdf.set_fill_color(255,255,255)
    pdf.rect(0,0,W,H,"F")

    # Golden border
    margin = 8
    pdf.set_line_width(3)
    pdf.set_draw_color(181, 142, 0)
    pdf.rect(margin, margin, W-2*margin, H-2*margin)
    pdf.set_line_width(0.8)
    pdf.set_draw_color(230, 210, 140)
    inner = margin+6
    pdf.rect(inner, inner, W-2*inner, H-2*inner)

    # Title
    pdf.set_xy(0,24)
    pdf.set_font("Helvetica","B",30)
    pdf.set_text_color(40,40,40)
    pdf.cell(0,12,"Certificate of Completion", align="C", ln=True)

    pdf.ln(6)
    pdf.set_font("Helvetica","",12)
    pdf.set_text_color(90,90,90)
    pdf.cell(0,8,"This is awarded to", align="C", ln=True)

    pdf.ln(6)
    pdf.set_font("Helvetica","B",28)
    pdf.set_text_color(20,20,20)
    pdf.cell(0,12,username, align="C", ln=True)

    pdf.ln(6)
    pdf.set_font("Helvetica","",14)
    pdf.cell(0,8,f"For successfully completing the subject: {subject}", align="C", ln=True)

    pdf.ln(8)
    pdf.set_font("Helvetica","B",14)
    pdf.cell(0,8,f"Score: {score}/{total}   ({pct}%)", align="C", ln=True)

    badge = determine_badge(pct)
    pdf.ln(10)
    pdf.set_font("Helvetica","I",12)
    pdf.set_text_color(80,60,30)
    pdf.cell(0,8,f"Badge awarded: {badge}", align="C", ln=True)

    # Certificate id/date/signature
    pdf.set_xy(18,H-30)
    pdf.set_font("Helvetica","",10)
    pdf.set_text_color(90,90,90)
    pdf.cell(60,6,f"Certificate ID: {cert_id}")
    pdf.set_xy(W-120,H-30)
    pdf.cell(100,6,f"Date: {datetime.now().strftime('%Y-%m-%d')}", align="R")
    sig_x, sig_y = W-90,H-45
    pdf.set_line_width(0.5)
    pdf.line(sig_x,sig_y,sig_x+60,sig_y)
    pdf.set_xy(sig_x,sig_y+2)
    pdf.set_font("Helvetica","",10)
    pdf.cell(60,6,"Instructor Signature", align="C")

    pdf.output(fname)
    return fname, badge, cert_id

def open_file_with_default_app(path):
    try:
        if platform.system()=="Windows": os.startfile(path)
        elif platform.system()=="Darwin": subprocess.call(["open", path])
        else: subprocess.call(["xdg-open", path])
    except: pass

# -----------------------
# Login Page
# -----------------------
class LoginPage(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Login — StudyBuddy")
        self.geometry("400x300")
        self.configure(bg=BG)
        self.build_ui()

    def build_ui(self):
        tk.Label(self, text="StudyBuddy Login", font=("Segoe UI",16,"bold"), bg=BG, fg=TEXT).pack(pady=12)
        tk.Label(self, text="Username", bg=BG, fg=MUTED).pack(anchor="w", padx=24)
        self.user_entry = tk.Entry(self)
        self.user_entry.pack(fill="x", padx=24, pady=6)
        tk.Label(self, text="Password", bg=BG, fg=MUTED).pack(anchor="w", padx=24)
        self.pass_entry = tk.Entry(self, show="*")
        self.pass_entry.pack(fill="x", padx=24, pady=6)
        btn_frame = tk.Frame(self, bg=BG)
        btn_frame.pack(pady=12)
        tk.Button(btn_frame, text="Login", bg=BTN_A, command=self.handle_login).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Register", bg=BTN_B, command=self.handle_register).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Guest", bg="#DCEEFF", command=self.handle_guest).pack(side="left", padx=6)

    def handle_login(self):
        u = self.user_entry.get().strip()
        p = self.pass_entry.get().strip()
        users = load_json(USERS_FILE)
        if u in users and users[u]==p:
            messagebox.showinfo("Welcome", f"Welcome back, {u}!", parent=self)
            self.destroy()
            app = QuizApp(u)
            app.mainloop()
        else:
            messagebox.showerror("Login failed", "Invalid username or password.", parent=self)

    def handle_register(self):
        u = self.user_entry.get().strip()
        p = self.pass_entry.get().strip()
        if not u or not p: return
        users = load_json(USERS_FILE)
        if u in users:
            messagebox.showerror("Register failed", "Username exists.", parent=self)
            return
        users[u]=p; save_json(USERS_FILE, users)
        prog = load_json(PROGRESS_FILE); prog.setdefault(u, {}); save_json(PROGRESS_FILE, prog)
        messagebox.showinfo("Registered", "Account created.", parent=self)

    def handle_guest(self):
        u = f"guest_{datetime.now().strftime('%H%M%S')}"
        prog = load_json(PROGRESS_FILE); prog.setdefault(u, {}); save_json(PROGRESS_FILE, prog)
        self.destroy()
        app = QuizApp(u)
        app.mainloop()

# -----------------------
# Main App
# -----------------------
class QuizApp(tk.Tk):
    def __init__(self, username):
        super().__init__()
        self.user = username
        self.current_subject = None
        self.current_chapter_key = None
        self.title(f"StudyBuddy — User: {self.user}")
        self.geometry("1200x780")
        self.configure(bg=BG)

        # Header
        header = tk.Frame(self,bg=BG,height=64)
        header.pack(fill="x",side="top")
        tk.Label(header,text="StudyBuddy",bg=BG,fg=TEXT,font=("Segoe UI",20,"bold")).pack(side="left",padx=18)
        tk.Label(header,text=f"User: {self.user}",bg=BG,fg=MUTED,font=("Segoe UI",10)).pack(side="left",padx=12)
        header_buttons = tk.Frame(header,bg=BG)
        header_buttons.pack(side="right",padx=12)
        self.cert_btn = tk.Button(header_buttons,text="Certificates",bg=BTN_A,fg=TEXT,command=self.open_cert_folder)
        self.cert_btn.pack(side="right",padx=6)

        # Left: subject cards
        self.cards_canvas = tk.Canvas(self,bg=BG,highlightthickness=0)
        self.cards_scroll = ttk.Scrollbar(self, orient="vertical", command=self.cards_canvas.yview)
        self.cards_frame = tk.Frame(self.cards_canvas, bg=BG)
        self.cards_frame.bind("<Configure>", lambda e:self.cards_canvas.configure(scrollregion=self.cards_canvas.bbox("all")))
        self.cards_canvas.create_window((0,0), window=self.cards_frame, anchor="nw")
        self.cards_canvas.configure(yscrollcommand=self.cards_scroll.set)
        self.cards_canvas.pack(side="left", fill="both", expand=True)
        self.cards_scroll.pack(side="right", fill="y")

        # Right: lesson panel
        self.right_panel = tk.Frame(self,bg=PANEL,width=420)
        self.right_panel.pack(side="right",fill="y")
        self.show_detail_panel_initial()

        self.build_cards()

    # -----------------------
    # Build cards
    # -----------------------
    def build_cards(self):
        QUESTIONS = load_json(QUESTIONS_FILE)
        for w in self.cards_frame.winfo_children(): w.destroy()
        palette = [CARD,"#F2F7FF","#F9FBFF","#EEF6FF"]
        i=0
        for subj, info in QUESTIONS.items():
            bgc = palette[i%len(palette)]; i+=1
            card = tk.Frame(self.cards_frame,bg=bgc,padx=12,pady=10)
            r=(i-1)//2; c=(i-1)%2
            card.grid(row=r,column=c,padx=12,pady=12,sticky="nw")
            tk.Label(card,text=subj,bg=bgc,fg=TEXT,font=("Segoe UI",12,"bold")).pack(anchor="w")
            chapters = info.get("chapters",{}); total=len(chapters); completed=0
            prog = load_json(PROGRESS_FILE)
            user_prog = prog.get(self.user,{})
            for ch in chapters:
                if user_prog.get(subj,{}).get(ch,{}).get("completed"): completed+=1
            tk.Label(card,text=f"{completed}/{total} chapters completed",bg=bgc,fg=MUTED).pack(anchor="w",pady=(6,0))
            p=ttk.Progressbar(card,orient="horizontal",length=240,mode="determinate")
            pct=int((completed/total)*100) if total else 0
            p['value']=pct
            p.pack(anchor="w",pady=6)
            btn_row=tk.Frame(card,bg=bgc); btn_row.pack(anchor="w",pady=(6,0))
            tk.Button(btn_row,text="Open",bg=BTN_A,fg=TEXT,command=lambda s=subj:self.open_subject(s)).pack(side="left",padx=6)

    # -----------------------
    # Subject / chapter panel
    # -----------------------
    def show_detail_panel_initial(self):
        QUESTIONS = load_json(QUESTIONS_FILE)
        first = next(iter(QUESTIONS.keys()),None)
        if first: self.open_subject(first)

    def show_detail_panel(self,empty=False):
        for w in self.right_panel.winfo_children(): w.destroy()
        f = tk.Frame(self.right_panel,bg=PANEL,padx=12,pady=12)
        f.pack(fill="both",expand=True,padx=12,pady=12)
        if empty: tk.Label(f,text="No subjects available",bg=PANEL,fg=TEXT).pack(); return
        tk.Label(f,text="Subject Details",bg=PANEL,fg=TEXT,font=("Segoe UI",14,"bold")).pack(anchor="nw")
        tk.Label(f,text="Chapters",bg=PANEL,fg=MUTED).pack(anchor="nw",pady=(8,0))
        self.chapters_listbox = tk.Listbox(f,bg="white",fg=TEXT,selectbackground=BTN_A,height=8)
        self.chapters_listbox.pack(fill="x",pady=6)
        self.chapters_listbox.bind("<<ListboxSelect>>",self.on_chapter_select)
        tk.Label(f,text="Lesson",bg=PANEL,fg=MUTED).pack(anchor="nw")
        self.lesson_text = tk.Text(f,bg="white",fg=TEXT,height=14,wrap="word")
        self.lesson_text.pack(fill="both",pady=6)
        btns = tk.Frame(f,bg=PANEL); btns.pack(fill="x",pady=6)
        self.mark_btn = tk.Button(btns,text="Mark Lesson Complete",bg=BTN_A,fg=TEXT,state="disabled",command=self.mark_lesson_complete)
        self.mark_btn.pack(side="left",padx=6)
        self.start_quiz_btn = tk.Button(btns,text="Start Quiz",bg=BTN_B,fg="white",state="disabled",command=self.start_quiz)
        self.start_quiz_btn.pack(side="left",padx=6)
        status_frame=tk.Frame(f,bg=PANEL); status_frame.pack(fill="x",pady=(6,0))
        tk.Label(status_frame,text="Score:",bg=PANEL,fg=MUTED).pack(side="left")
        self.score_label=tk.Label(status_frame,text="0",bg=PANEL,fg=TEXT); self.score_label.pack(side="left",padx=6)
        tk.Label(status_frame,text="Rewards:",bg=PANEL,fg=MUTED).pack(side="left",padx=(12,4))
        self.rewards_label=tk.Label(status_frame,text="0 pts",bg=PANEL,fg=TEXT); self.rewards_label.pack(side="left")

    def open_subject(self,subject):
        self.current_subject = subject
        QUESTIONS = load_json(QUESTIONS_FILE)
        chapters=list(QUESTIONS.get(subject,{}).get("chapters",{}).keys())
        self.show_detail_panel()
        self.chapters_listbox.delete(0,tk.END)
        for ch in chapters: self.chapters_listbox.insert(tk.END,ch)
        self.lesson_text.delete("1.0",tk.END)

    def on_chapter_select(self,evt):
        sel=self.chapters_listbox.curselection()
        if not sel: return
        ch_name=self.chapters_listbox.get(sel[0])
        self.current_chapter_key=ch_name
        QUESTIONS=load_json(QUESTIONS_FILE)
        lesson=QUESTIONS.get(self.current_subject,{}).get("chapters",{}).get(ch_name,{}).get("lesson","")
        self.lesson_text.delete("1.0",tk.END)
        self.lesson_text.insert(tk.END,lesson)
        self.mark_btn.config(state="normal")
        self.start_quiz_btn.config(state="normal")

    def mark_lesson_complete(self):
        prog=load_json(PROGRESS_FILE)
        user_prog=prog.setdefault(self.user,{})
        subj_prog=user_prog.setdefault(self.current_subject,{})
        chap_prog=subj_prog.setdefault(self.current_chapter_key,{})
        chap_prog["completed"]=True
        save_json(PROGRESS_FILE,prog)
        messagebox.showinfo("Completed","Lesson marked complete!")
        self.build_cards()

    # -----------------------
    # Quiz
    # -----------------------
    def start_quiz(self):
        sel=self.current_chapter_key
        if not sel: return
        QUESTIONS=load_json(QUESTIONS_FILE)
        quiz=QUESTIONS.get(self.current_subject,{}).get("chapters",{}).get(sel,{}).get("quiz",[])
        if not quiz: messagebox.showinfo("Quiz","No quiz available."); return
        QuizWindow(self.user,self.current_subject,sel,quiz,self)

    # -----------------------
    # Certificates
    # -----------------------
    def open_cert_folder(self):
        path=os.path.abspath(CERT_DIR)
        messagebox.showinfo("Certificates", f"Folder: {path}")
        open_file_with_default_app(path)

# -----------------------
# Quiz Window
# -----------------------
class QuizWindow(tk.Toplevel):
    def __init__(self,user,subject,chapter,quiz,app):
        super().__init__(app)
        self.user=user; self.subject=subject; self.chapter=chapter; self.quiz=quiz
        self.app=app; self.q_index=0; self.score=0
        self.title(f"Quiz — {subject} | {chapter}")
        self.geometry("640x480")
        self.build_ui()
        self.load_question()

    def build_ui(self):
        self.q_label=tk.Label(self,text="",wraplength=600,font=("Segoe UI",12),justify="left")
        self.q_label.pack(pady=12)
        self.var=tk.StringVar()
        self.opt_buttons=[]
        for i in range(4):
            b=tk.Radiobutton(self,text="",variable=self.var,value="",wraplength=550,anchor="w",justify="left")
            b.pack(fill="x",padx=24,pady=4)
            self.opt_buttons.append(b)
        self.next_btn=tk.Button(self,text="Next",command=self.next_question,bg=BTN_A,fg=TEXT)
        self.next_btn.pack(pady=12)

    def load_question(self):
        q=self.quiz[self.q_index]
        self.q_label.config(text=q["question"])
        self.var.set(None)
        for b,opt in zip(self.opt_buttons,q["options"]):
            b.config(text=opt,value=opt)

    def next_question(self):
        sel=self.var.get()
        correct=self.quiz[self.q_index]["answer"]
        if sel==correct: self.score+=1
        self.q_index+=1
        if self.q_index>=len(self.quiz):
            messagebox.showinfo("Quiz Completed",f"Score: {self.score}/{len(self.quiz)}")
            self.save_progress()
            self.destroy()
            fname,badge,_=generate_certificate(self.user,self.subject,self.score,len(self.quiz))
            open_file_with_default_app(fname)
            self.app.build_cards()
        else: self.load_question()

    def save_progress(self):
        prog=load_json(PROGRESS_FILE)
        subj_prog=prog.setdefault(self.user,{}).setdefault(self.subject,{})
        chap_prog=subj_prog.setdefault(self.chapter,{})
        chap_prog["quiz_score"]=self.score
        save_json(PROGRESS_FILE,prog)

# -----------------------
# Run
# -----------------------
if __name__=="__main__":
    ensure_files()
    LoginPage().mainloop()

