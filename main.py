import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3, hashlib
import networkx as nx
import matplotlib.pyplot as plt
import os

# ================= DATABASE =================
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()

# Create Tables
cursor.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS flights(source TEXT, dest TEXT, fuel REAL, time REAL)")
conn.commit()

# Seed Flights if empty
cursor.execute("SELECT COUNT(*) FROM flights")
if cursor.fetchone()[0] == 0:
    flights = [
        ("DEL","LKO",300,1.2),("DEL","PAT",450,1.8),
        ("LKO","PAT",200,1.0),("PAT","VNS",150,0.8),
        ("VNS","BOM",600,2.5),("DEL","BOM",700,2.2),
        ("BOM","PNQ",120,0.5),("PNQ","BLR",400,1.5),
        ("BLR","STV",500,2.0),("STV","DEL",650,2.3)
    ]
    cursor.executemany("INSERT INTO flights VALUES(?,?,?,?)", flights)
    conn.commit()

# ================= AUTH =================
def hash_pass(p):
    return hashlib.sha256(p.encode()).hexdigest()

def register(u, p):
    print("\n===== REGISTER ATTEMPT =====")
    print("Username:", u)
    print("Password:", p)
    print("Hashed :", hash_pass(p))

    try:
        cursor.execute("INSERT INTO users(username,password) VALUES(?,?)",
                       (u, hash_pass(p)))
        conn.commit()
        print("Status  : SUCCESS\n")
        return True
    except:
        print("Status  : FAILED (User Exists)\n")
        return False

def login(u, p):
    print("\n===== LOGIN ATTEMPT =====")
    print("Username:", u)
    print("Password:", p)
    print("Hashed :", hash_pass(p))

    cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                   (u, hash_pass(p)))
    result = cursor.fetchone()

    if result:
        print("Status  : LOGIN SUCCESS\n")
    else:
        print("Status  : LOGIN FAILED\n")

    return result

# ================= GRAPH =================
G = nx.DiGraph()
cursor.execute("SELECT * FROM flights")
for s, d, f, t in cursor.fetchall():
    G.add_edge(s, d, fuel=f, time=t)

# ================= MAIN UI =================
def open_main():
    root = tk.Tk()
    root.title("Flight Optimizer Pro")
    root.geometry("1150x720")
    root.configure(bg="#e2e8f0")

    sidebar = tk.Frame(root, bg="#c7d2fe", width=260)
    sidebar.pack(side="left", fill="y")

    tk.Label(sidebar, text="✈ Flight Pro",
             bg="#c7d2fe", fg="#1e293b",
             font=("Segoe UI",18,"bold")).pack(pady=25)

    airports = list(G.nodes)

    start = ttk.Combobox(sidebar, values=airports)
    start.set("Source Airport")
    start.pack(pady=12, padx=20)

    end = ttk.Combobox(sidebar, values=airports)
    end.set("Destination Airport")
    end.pack(pady=12, padx=20)

    opt = ttk.Combobox(sidebar, values=["fuel","time"])
    opt.set("Optimize By")
    opt.pack(pady=12, padx=20)

    main = tk.Frame(root, bg="#f8fafc")
    main.pack(expand=True, fill="both")

    tk.Label(main, text="Dashboard",
             bg="#f8fafc", fg="#0f172a",
             font=("Segoe UI",24,"bold")).pack(pady=20)

    def card(parent):
        return tk.Frame(parent, bg="white",
                        highlightbackground="#cbd5f5",
                        highlightthickness=1)

    route_card = card(main)
    route_card.pack(fill="x", padx=30, pady=10)

    route_label = tk.Label(route_card, text="Best Route",
                           bg="white", font=("Segoe UI",14,"bold"))
    route_label.pack(pady=20)

    stats = tk.Frame(main, bg="#f8fafc")
    stats.pack()

    def stat(title):
        f = card(stats)
        l = tk.Label(f, text=title, bg="white",
                     font=("Segoe UI",12,"bold"))
        l.pack(padx=35, pady=20)
        return f, l

    f1,l1 = stat("Fuel"); f1.grid(row=0,column=0,padx=10)
    f2,l2 = stat("Time"); f2.grid(row=0,column=1,padx=10)
    f3,l3 = stat("Stops"); f3.grid(row=0,column=2,padx=10)

    routes_box = card(main)
    routes_box.pack(fill="both", expand=True, padx=30, pady=15)

    routes_label = tk.Label(routes_box, text="All Routes",
                            bg="white", justify="left")
    routes_label.pack(anchor="w", padx=10, pady=10)

    def find():
        try:
            s,e,w = start.get(), end.get(), opt.get()
            best = nx.shortest_path(G, s, e, weight=w)

            fuel = time = 0
            for i in range(len(best)-1):
                d = G[best[i]][best[i+1]]
                fuel += d['fuel']
                time += d['time']

            route_label.config(text=" → ".join(best))
            l1.config(text=f"{fuel} L")
            l2.config(text=f"{time} hr")
            l3.config(text=f"{len(best)-1}")

            paths = list(nx.all_simple_paths(G, s, e))
            routes_label.config(text="\n".join(
                [f"{i+1}. {' → '.join(p)}" for i,p in enumerate(paths)]
            ))

            pos = nx.spring_layout(G)
            plt.figure()
            nx.draw(G, pos, with_labels=True)
            plt.show()

        except:
            messagebox.showerror("Error","Invalid Input")

    tk.Button(sidebar,text="Find Route",
              bg="#4ade80", command=find).pack(pady=20)

    def logout():
        root.destroy()
        open_auth()

    tk.Button(sidebar,text="Logout",
              bg="#f87171", command=logout).pack()

    root.mainloop()

# ================= AUTH UI =================
def open_auth():
    auth = tk.Tk()
    auth.geometry("450x520")
    auth.configure(bg="#e2e8f0")
    auth.title("Login")

    card = tk.Frame(auth,bg="white",padx=30,pady=30)
    card.place(relx=0.5,rely=0.5,anchor="center")

    tk.Label(card,text="Welcome Back ✈",
             bg="white",font=("Segoe UI",20,"bold")).pack(pady=10)

    mode = tk.StringVar(value="login")

    username = tk.Entry(card,width=28,font=("Segoe UI",11))
    username.pack(pady=10)

    password = tk.Entry(card,show="*",width=28)
    password.pack(pady=10)

    def switch():
        if mode.get()=="login":
            mode.set("signup")
            btn.config(text="Create Account")
            title.config(text="Create Account ✨")
        else:
            mode.set("login")
            btn.config(text="Login")
            title.config(text="Welcome Back ✈")

    def action():
        u,p = username.get(), password.get()

        if mode.get()=="login":
            if login(u,p):
                auth.destroy()
                open_main()
            else:
                messagebox.showerror("Error","Invalid Login")
        else:
            if register(u,p):
                messagebox.showinfo("Success","Account Created")
            else:
                messagebox.showerror("Error","User Exists")

    title = tk.Label(card,text="Welcome Back ✈",
                     bg="white",font=("Segoe UI",16))
    title.pack()

    btn = tk.Button(card,text="Login",
                    bg="#6366f1",fg="white",
                    width=22,command=action)
    btn.pack(pady=15)

    tk.Button(card,text="Switch Login / Signup",
              bg="#e5e7eb",command=switch).pack()

    auth.mainloop()

# ================= START =================
open_auth()