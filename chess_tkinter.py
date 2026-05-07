"""
Chess Game — Pure Python + Tkinter
Run: python chess_tkinter.py
"""
import tkinter as tk
from tkinter import font as tkfont

BOARD_SIZE  = 560
SQ          = BOARD_SIZE // 8
PANEL_WIDTH = 230

LIGHT_SQ  = "#f0d9b5";  DARK_SQ   = "#b58863"
SEL_LIGHT = "#f7f769";  SEL_DARK  = "#baca2b"
LAST_LIGHT= "#cdd26a";  LAST_DARK = "#aaa23a"
CHECK_SQ  = "#c83c3c"
CAP_LIGHT = "#e07060";  CAP_DARK  = "#b84040"   # capture square highlight
DOT_LIGHT = "#9dab7c";  DOT_DARK  = "#6b7a4a"   # empty move square dot
BG="#161b22"; PANEL_BG="#0d1117"; CARD_BG="#21262d"
GOLD="#c8a033"; TEXT_MAIN="#e6edf3"; TEXT_DIM="#7d8590"
RED_TEXT="#da3633"; BTN_BG="#c8a033"; BTN_FG="#0d1117"

SYMBOLS = {
    "white": {"king":"♔","queen":"♕","rook":"♖","bishop":"♗","knight":"♘","pawn":"♙"},
    "black": {"king":"♚","queen":"♛","rook":"♜","bishop":"♝","knight":"♞","pawn":"♟"},
}
FILES="abcdefgh"; RANKS="87654321"

def in_bounds(r,c): return 0<=r<8 and 0<=c<8
def opp(color):     return "black" if color=="white" else "white"

class Piece:
    def __init__(self,color,kind): self.color=color; self.kind=kind; self.moved=False
    def symbol(self): return SYMBOLS[self.color][self.kind]
    def pseudo_moves(self,r,c,board,ep=None,cr=None): return []

class Pawn(Piece):
    def __init__(self,color): super().__init__(color,"pawn")
    def pseudo_moves(self,r,c,board,ep=None,cr=None):
        moves=[]; d=-1 if self.color=="white" else 1; start=6 if self.color=="white" else 1
        if in_bounds(r+d,c) and board[r+d][c] is None:
            moves.append((r+d,c))
            if r==start and board[r+2*d][c] is None: moves.append((r+2*d,c))
        for dc in(-1,1):
            nr,nc=r+d,c+dc
            if in_bounds(nr,nc):
                t=board[nr][nc]
                if t and t.color!=self.color: moves.append((nr,nc))
                if ep and (nr,nc)==ep:        moves.append((nr,nc))
        return moves

class Rook(Piece):
    def __init__(self,color): super().__init__(color,"rook")
    def pseudo_moves(self,r,c,board,ep=None,cr=None):
        moves=[]
        for dr,dc in((-1,0),(1,0),(0,-1),(0,1)):
            nr,nc=r+dr,c+dc
            while in_bounds(nr,nc):
                t=board[nr][nc]
                if t:
                    if t.color!=self.color: moves.append((nr,nc))
                    break
                moves.append((nr,nc)); nr+=dr; nc+=dc
        return moves

class Knight(Piece):
    def __init__(self,color): super().__init__(color,"knight")
    def pseudo_moves(self,r,c,board,ep=None,cr=None):
        return [(r+dr,c+dc) for dr,dc in((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1))
                if in_bounds(r+dr,c+dc) and(board[r+dr][c+dc] is None or board[r+dr][c+dc].color!=self.color)]

class Bishop(Piece):
    def __init__(self,color): super().__init__(color,"bishop")
    def pseudo_moves(self,r,c,board,ep=None,cr=None):
        moves=[]
        for dr,dc in((-1,-1),(-1,1),(1,-1),(1,1)):
            nr,nc=r+dr,c+dc
            while in_bounds(nr,nc):
                t=board[nr][nc]
                if t:
                    if t.color!=self.color: moves.append((nr,nc))
                    break
                moves.append((nr,nc)); nr+=dr; nc+=dc
        return moves

class Queen(Piece):
    def __init__(self,color): super().__init__(color,"queen")
    def pseudo_moves(self,r,c,board,ep=None,cr=None):
        moves=[]
        for dr,dc in((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
            nr,nc=r+dr,c+dc
            while in_bounds(nr,nc):
                t=board[nr][nc]
                if t:
                    if t.color!=self.color: moves.append((nr,nc))
                    break
                moves.append((nr,nc)); nr+=dr; nc+=dc
        return moves

class King(Piece):
    def __init__(self,color): super().__init__(color,"king")
    def pseudo_moves(self,r,c,board,ep=None,cr=None):
        moves=[]
        for dr,dc in((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
            nr,nc=r+dr,c+dc
            if in_bounds(nr,nc) and(board[nr][nc] is None or board[nr][nc].color!=self.color):
                moves.append((nr,nc))
        if cr:
            base=7 if self.color=="white" else 0; rights=cr[self.color]
            if r==base and c==4:
                if rights["kingside"] and not board[base][5] and not board[base][6]:    moves.append((base,6))
                if rights["queenside"] and not board[base][3] and not board[base][2] and not board[base][1]: moves.append((base,2))
        return moves

def find_king(board,color):
    for r in range(8):
        for c in range(8):
            p=board[r][c]
            if p and p.kind=="king" and p.color==color: return r,c
    return None,None

def is_attacked(board,r,c,by_color):
    no_cr={"white":{"kingside":False,"queenside":False},"black":{"kingside":False,"queenside":False}}
    for br in range(8):
        for bc in range(8):
            p=board[br][bc]
            if p and p.color==by_color and (r,c) in p.pseudo_moves(br,bc,board,None,no_cr):
                return True
    return False

def in_check(board,color):
    r,c=find_king(board,color)
    return r is not None and is_attacked(board,r,c,opp(color))

def apply_move(board,fr,fc,tr,tc,ep,promo=None):
    nb=[row[:] for row in board]; piece=nb[fr][fc]
    if piece.kind=="pawn" and ep and (tr,tc)==ep: nb[fr][tc]=None
    if piece.kind=="king":
        base=7 if piece.color=="white" else 0
        if fc==4 and tc==6: nb[base][5]=nb[base][7]; nb[base][7]=None
        elif fc==4 and tc==2: nb[base][3]=nb[base][0]; nb[base][0]=None
    if promo:
        cls={"queen":Queen,"rook":Rook,"bishop":Bishop,"knight":Knight}[promo]
        nb[tr][tc]=cls(piece.color)
    else: nb[tr][tc]=piece
    nb[fr][fc]=None; return nb

def legal_moves(board,r,c,turn,ep,cr):
    piece=board[r][c]
    if not piece or piece.color!=turn: return []
    result=[]
    for tr,tc in piece.pseudo_moves(r,c,board,ep,cr):
        if piece.kind=="king" and abs(tc-c)==2:
            base=7 if piece.color=="white" else 0
            if in_check(board,piece.color): continue
            mid=5 if tc==6 else 3
            if is_attacked(board,base,mid,opp(piece.color)): continue
            if is_attacked(board,base,tc, opp(piece.color)): continue
        nb=apply_move(board,r,c,tr,tc,ep)
        if not in_check(nb,piece.color): result.append((tr,tc))
    return result

def has_moves(board,color,ep,cr):
    for r in range(8):
        for c in range(8):
            p=board[r][c]
            if p and p.color==color and legal_moves(board,r,c,color,ep,cr): return True
    return False

def notation(rec):
    if rec.get("castle")=="K": return "O-O"
    if rec.get("castle")=="Q": return "O-O-O"
    p=rec["piece"]; L={"pawn":"","rook":"R","knight":"N","bishop":"B","queen":"Q","king":"K"}
    s=""
    if p.kind=="pawn":
        if rec.get("cap") or rec.get("ep"): s=FILES[rec["fc"]]+"x"
    else:
        s=L[p.kind]
        if rec.get("cap"): s+="x"
    s+=FILES[rec["tc"]]+RANKS[rec["tr"]]
    if rec.get("promo"): s+="="+L[rec["promo"]].upper()
    return s

class GameState:
    BACK=[Rook,Knight,Bishop,Queen,King,Bishop,Knight,Rook]
    def __init__(self): self.reset()
    def reset(self):
        self.board=[[None]*8 for _ in range(8)]; self.turn="white"
        self.ep=None
        self.cr={"white":{"kingside":True,"queenside":True},"black":{"kingside":True,"queenside":True}}
        self.history=[]; self.captured={"white":[],"black":[]}; self.status="playing"
        for c,Cls in enumerate(self.BACK):
            self.board[0][c]=Cls("black"); self.board[7][c]=Cls("white")
        for c in range(8):
            self.board[1][c]=Pawn("black"); self.board[6][c]=Pawn("white")

    def get_legal(self,r,c): return legal_moves(self.board,r,c,self.turn,self.ep,self.cr)
    def needs_promo(self,fr,fc,tr):
        p=self.board[fr][fc]
        return p and p.kind=="pawn" and((p.color=="white" and tr==0)or(p.color=="black" and tr==7))

    def move(self,fr,fc,tr,tc,promo=None):
        piece=self.board[fr][fc]; opponent=opp(piece.color)
        dcap=self.board[tr][tc]
        is_ep=piece.kind=="pawn" and self.ep and(tr,tc)==self.ep
        cap=dcap or(self.board[fr][tc] if is_ep else None)
        if cap: self.captured[piece.color].append(cap)
        castle=None
        if piece.kind=="king" and fc==4:
            if tc==6: castle="K"
            elif tc==2: castle="Q"
        if piece.kind=="king":
            self.cr[piece.color]["kingside"]=False; self.cr[piece.color]["queenside"]=False
        if piece.kind=="rook":
            if fc==0: self.cr[piece.color]["queenside"]=False
            if fc==7: self.cr[piece.color]["kingside"]=False
        if dcap and dcap.kind=="rook":
            if tc==0: self.cr[dcap.color]["queenside"]=False
            if tc==7: self.cr[dcap.color]["kingside"]=False
        self.ep=((fr+tr)//2,fc) if piece.kind=="pawn" and abs(tr-fr)==2 else None
        self.board=apply_move(self.board,fr,fc,tr,tc,self.ep if is_ep else None,promo)
        rec={"piece":piece,"fr":fr,"fc":fc,"tr":tr,"tc":tc,"cap":cap,"promo":promo,"castle":castle,"ep":is_ep}
        rec["note"]=notation(rec); self.history.append(rec)
        self.turn=opponent
        chk=in_check(self.board,opponent); anyl=has_moves(self.board,opponent,self.ep,self.cr)
        if not anyl: self.status="checkmate" if chk else "stalemate"
        elif chk:    self.status="check"
        else:        self.status="playing"

    def move_pairs(self):
        pairs=[]
        for i in range(0,len(self.history),2):
            w=self.history[i]["note"]; b=self.history[i+1]["note"] if i+1<len(self.history) else ""
            pairs.append((i//2+1,w,b))
        return pairs


class ChessApp:
    def __init__(self,root):
        self.root=root; self.game=GameState(); self.sel=None; self.valid=[]
        self._build(); self._draw_board(); self._update_panel()

    def _build(self):
        self.root.title("Chess"); self.root.configure(bg=BG); self.root.resizable(False,False)
        self.canvas=tk.Canvas(self.root,width=BOARD_SIZE,height=BOARD_SIZE,bg=BG,highlightthickness=0)
        self.canvas.pack(side=tk.LEFT)
        self.canvas.bind("<Button-1>",self._click)
        p=tk.Frame(self.root,bg=PANEL_BG,width=PANEL_WIDTH,height=BOARD_SIZE)
        p.pack(side=tk.RIGHT,fill=tk.Y); p.pack_propagate(False)
        self.status_var=tk.StringVar(value="White to move")
        self.status_lbl=tk.Label(p,textvariable=self.status_var,font=("Helvetica",13,"bold"),
            fg=TEXT_MAIN,bg=CARD_BG,wraplength=PANEL_WIDTH-20,justify="left",anchor="w",padx=10,pady=8)
        self.status_lbl.pack(fill=tk.X,padx=8,pady=(12,4))
        tk.Button(p,text="New Game",font=("Helvetica",12,"bold"),fg=BTN_FG,bg=BTN_BG,
            activebackground="#a07828",activeforeground=BTN_FG,relief=tk.FLAT,cursor="hand2",
            command=self._new).pack(fill=tk.X,padx=8,pady=4)
        tk.Frame(p,bg=TEXT_DIM,height=1).pack(fill=tk.X,padx=8,pady=4)
        tk.Label(p,text="CAPTURED",font=("Helvetica",8,"bold"),fg=GOLD,bg=PANEL_BG,anchor="w").pack(fill=tk.X,padx=10)
        self.cap_w=tk.StringVar(value="White: —"); self.cap_b=tk.StringVar(value="Black: —")
        for v in(self.cap_w,self.cap_b):
            tk.Label(p,textvariable=v,font=("Segoe UI Symbol",11),fg=TEXT_MAIN,bg=CARD_BG,
                anchor="w",padx=8,pady=3,wraplength=PANEL_WIDTH-20).pack(fill=tk.X,padx=8,pady=(0,2))
        tk.Frame(p,bg=TEXT_DIM,height=1).pack(fill=tk.X,padx=8,pady=4)
        tk.Label(p,text="MOVE HISTORY",font=("Helvetica",8,"bold"),fg=GOLD,bg=PANEL_BG,anchor="w").pack(fill=tk.X,padx=10)
        hf=tk.Frame(p,bg=CARD_BG); hf.pack(fill=tk.BOTH,expand=True,padx=8,pady=(0,8))
        sb=tk.Scrollbar(hf,orient=tk.VERTICAL,bg=CARD_BG)
        self.hist=tk.Listbox(hf,yscrollcommand=sb.set,font=("Courier New",11),fg=TEXT_MAIN,bg=CARD_BG,
            selectbackground=CARD_BG,selectforeground=GOLD,relief=tk.FLAT,bd=0,
            highlightthickness=0,activestyle="none")
        sb.config(command=self.hist.yview); sb.pack(side=tk.RIGHT,fill=tk.Y)
        self.hist.pack(side=tk.LEFT,fill=tk.BOTH,expand=True)

    def _draw_board(self):
        self.canvas.delete("all")
        g=self.game
        last=g.history[-1] if g.history else None
        kchk=None
        if g.status in("check","checkmate"):
            kr,kc=find_king(g.board,g.turn); kchk=(kr,kc)

        # Split valid moves
        cap_sq  = {(r,c) for r,c in self.valid if g.board[r][c]}
        move_sq = {(r,c) for r,c in self.valid if not g.board[r][c]}

        # ── 1. Square backgrounds ─────────────────────────────────────────────
        for r in range(8):
            for c in range(8):
                x1,y1=c*SQ,r*SQ; x2,y2=x1+SQ,y1+SQ; lt=(r+c)%2==0
                if kchk and(r,c)==kchk:                  col=CHECK_SQ
                elif self.sel==(r,c):                     col=SEL_LIGHT if lt else SEL_DARK
                elif (r,c) in cap_sq:                     col=CAP_LIGHT if lt else CAP_DARK
                elif last and(r,c)in((last["fr"],last["fc"]),(last["tr"],last["tc"])):
                                                          col=LAST_LIGHT if lt else LAST_DARK
                elif lt:                                  col=LIGHT_SQ
                else:                                     col=DARK_SQ
                self.canvas.create_rectangle(x1,y1,x2,y2,fill=col,outline="")

        # ── 2. Dots on empty valid-move squares ──────────────────────────────
        for (mr,mc) in move_sq:
            cx,cy=mc*SQ+SQ//2,mr*SQ+SQ//2; r2=int(SQ*0.16); lt=(mr+mc)%2==0
            self.canvas.create_oval(cx-r2,cy-r2,cx+r2,cy+r2,
                                    fill=(DOT_LIGHT if lt else DOT_DARK),outline="")

        # ── 3. Gold dashed arrows: selected piece → each valid move ──────────
        if self.sel and self.valid:
            sx=self.sel[1]*SQ+SQ//2; sy=self.sel[0]*SQ+SQ//2
            for (mr,mc) in self.valid:
                dx=mc*SQ+SQ//2; dy=mr*SQ+SQ//2
                self.canvas.create_line(sx,sy,dx,dy,
                    fill=GOLD,width=2,arrow=tk.LAST,
                    arrowshape=(10,13,5),dash=(5,3))

        # ── 4. Ghost piece at every valid-move square ─────────────────────────
        #    Blue-tinted version of the selected piece shows where it will land
        sel_piece=g.board[self.sel[0]][self.sel[1]] if self.sel else None
        ghost_font=tkfont.Font(family="Segoe UI Symbol",size=int(SQ*0.52))
        if sel_piece:
            for (mr,mc) in self.valid:
                cx=mc*SQ+SQ//2; cy=mr*SQ+SQ//2
                self.canvas.create_text(cx,cy,text=sel_piece.symbol(),
                                        font=ghost_font,fill="#7ab0d8")

        # ── 5. Real pieces — always on top ───────────────────────────────────
        pf=tkfont.Font(family="Segoe UI Symbol",size=int(SQ*0.60))
        for r in range(8):
            for c in range(8):
                p=g.board[r][c]
                if not p: continue
                cx,cy=c*SQ+SQ//2,r*SQ+SQ//2
                self.canvas.create_text(cx+2,cy+2,text=p.symbol(),font=pf,
                    fill="#333333" if p.color=="white" else "#888888")
                self.canvas.create_text(cx,cy,text=p.symbol(),font=pf,
                    fill="#ffffff" if p.color=="white" else "#1a0f00")

        # ── 6. Coordinates ────────────────────────────────────────────────────
        cf=tkfont.Font(family="Helvetica",size=8,weight="bold")
        for i in range(8):
            self.canvas.create_text(i*SQ+SQ-4,7*SQ+SQ-4,text=FILES[i],anchor="se",font=cf,fill=GOLD)
            self.canvas.create_text(4,i*SQ+4,text=RANKS[i],anchor="nw",font=cf,fill=GOLD)

    def _update_panel(self):
        g=self.game; s=g.status; t=g.turn
        if s=="checkmate":   txt=("Black" if t=="white" else "White")+" wins!\nCheckmate"; fg=GOLD
        elif s=="stalemate": txt="Draw\nStalemate"; fg=GOLD
        elif s=="check":     txt=("White" if t=="white" else "Black")+" to move\n⚠ In check!"; fg=RED_TEXT
        else:                txt=("White" if t=="white" else "Black")+" to move"; fg=TEXT_MAIN
        self.status_var.set(txt); self.status_lbl.config(fg=fg)
        ORDER=["queen","rook","bishop","knight","pawn"]
        def sym(pieces):
            s=sorted(pieces,key=lambda p:ORDER.index(p.kind)); return "".join(p.symbol() for p in s) or "—"
        self.cap_w.set("White: "+sym(g.captured["white"])); self.cap_b.set("Black: "+sym(g.captured["black"]))
        self.hist.delete(0,tk.END)
        for num,w,b in g.move_pairs(): self.hist.insert(tk.END,f" {num:2}.  {w:<8} {b}")
        if g.history: self.hist.itemconfig(self.hist.size()-1,fg=GOLD); self.hist.see(tk.END)

    def _click(self,event):
        if self.game.status in("checkmate","stalemate"): return
        c,r=event.x//SQ,event.y//SQ
        if not in_bounds(r,c): return
        clicked=self.game.board[r][c]
        if self.sel:
            if(r,c) in self.valid:
                if self.game.needs_promo(self.sel[0],self.sel[1],r): self._promo(self.sel,(r,c))
                else: self._exec(self.sel,(r,c))
                return
            if clicked and clicked.color==self.game.turn:
                self.sel=(r,c); self.valid=self.game.get_legal(r,c); self._draw_board(); return
            self.sel=None; self.valid=[]; self._draw_board(); return
        if clicked and clicked.color==self.game.turn:
            self.sel=(r,c); self.valid=self.game.get_legal(r,c); self._draw_board()

    def _exec(self,f,t,promo=None):
        self.game.move(f[0],f[1],t[0],t[1],promo); self.sel=None; self.valid=[]
        self._draw_board(); self._update_panel()
        if self.game.status in("checkmate","stalemate"):
            orig=self.status_lbl.cget("bg")
            self.status_lbl.config(bg=GOLD); self.root.after(400,lambda:self.status_lbl.config(bg=orig))

    def _promo(self,f,t):
        color=self.game.board[f[0]][f[1]].color
        dlg=tk.Toplevel(self.root); dlg.title("Promote"); dlg.configure(bg=BG)
        dlg.resizable(False,False); dlg.grab_set()
        tk.Label(dlg,text="Choose promotion:",font=("Helvetica",12),fg=TEXT_MAIN,bg=BG).pack(padx=16,pady=(12,6))
        bf=tk.Frame(dlg,bg=BG); bf.pack(padx=16,pady=(0,12))
        for k in("queen","rook","bishop","knight"):
            tk.Button(bf,text=f"{SYMBOLS[color][k]}\n{k}",font=("Segoe UI Symbol",22),
                fg=TEXT_MAIN,bg=CARD_BG,activebackground=GOLD,activeforeground=BTN_FG,
                relief=tk.FLAT,width=4,cursor="hand2",
                command=lambda k=k:(dlg.destroy(),self._exec(f,t,k))).pack(side=tk.LEFT,padx=4)
        self.root.update_idletasks()
        x=self.root.winfo_x()+BOARD_SIZE//2-130; y=self.root.winfo_y()+BOARD_SIZE//2-70
        dlg.geometry(f"+{x}+{y}")

    def _new(self):
        self.game=GameState(); self.sel=None; self.valid=[]
        self._draw_board(); self._update_panel()

def main():
    root=tk.Tk(); root.geometry(f"{BOARD_SIZE+PANEL_WIDTH}x{BOARD_SIZE}")
    ChessApp(root); root.mainloop()

if __name__=="__main__": main()