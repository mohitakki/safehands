import tkinter as t

r = t.Tk()
r.geometry("820x520+500+460")
r.attributes("-topmost", True)
r.title("SafeHands verification")
l = t.Label(r, text="Click target", font=("Sans", 28), bg="orange")
l.pack(fill="both", expand=True)
e = t.Entry(r, font=("Sans", 22))
e.pack(fill="x")


def event(ev):
    print(ev.type, ev.x_root, ev.y_root, ev.keysym, ev.num, flush=True)
    l.config(
        text=f"Event {ev.type} at Acer ({ev.x_root}, {ev.y_root - 210})",
        bg="lightgreen",
    )
    e.focus_set()


r.bind("<Button>", event)
r.bind("<MouseWheel>", event)
r.bind("<ButtonRelease>", event)
r.bind("<Control-l>", event)


def pos():
    r.title("SafeHands verification " + str(r.tk.call("clock", "milliseconds")))
    r.lift()
    print(r.winfo_pointerxy(), flush=True)
    r.after(500, pos)


pos()
r.after(500, r.lift)
r.after(550, lambda: r.attributes("-topmost", True))
r.mainloop()
