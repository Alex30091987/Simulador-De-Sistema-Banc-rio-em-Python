
import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import dataclass, field
from typing import List, Dict
import math
from datetime import datetime


# =========================
# MODELOS DE DOMÍNIO
# =========================

@dataclass
class Cliente:
    id: int
    nome: str
    cpf: str


@dataclass
class Movimento:
    data_hora: datetime
    tipo: str
    valor: float
    descricao: str


@dataclass
class Conta:
    numero: int
    cliente: Cliente
    saldo: float = 0.0
    historico: List[Movimento] = field(default_factory=list)

    def registrar_movimento(self, tipo: str, valor: float, descricao: str):
        self.historico.append(
            Movimento(data_hora=datetime.now(), tipo=tipo, valor=valor, descricao=descricao)
        )


class Banco:
    def __init__(self, nome: str):
        self.nome = nome
        self.clientes: Dict[int, Cliente] = {}
        self.contas: Dict[int, Conta] = {}
        self._next_cliente_id = 1
        self._next_conta_numero = 1001

    # ---------- Clientes ----------
    def criar_cliente(self, nome: str, cpf: str) -> Cliente:
        cliente = Cliente(id=self._next_cliente_id, nome=nome, cpf=cpf)
        self.clientes[cliente.id] = cliente
        self._next_cliente_id += 1
        return cliente

    # ---------- Contas ------------
    def criar_conta(self, cliente_id: int, saldo_inicial: float = 0.0) -> Conta:
        cliente = self.clientes.get(cliente_id)
        if not cliente:
            raise ValueError("Cliente não encontrado")

        conta = Conta(numero=self._next_conta_numero, cliente=cliente, saldo=saldo_inicial)
        conta.registrar_movimento("Abertura", saldo_inicial, "Saldo inicial da conta")
        self.contas[conta.numero] = conta
        self._next_conta_numero += 1
        return conta

    def obter_conta(self, numero: int) -> Conta:
        conta = self.contas.get(numero)
        if not conta:
            raise ValueError("Conta não encontrada")
        return conta

    # ---------- Operações ----------
    def depositar(self, numero_conta: int, valor: float):
        if valor <= 0:
            raise ValueError("Valor do depósito deve ser maior que zero")
        conta = self.obter_conta(numero_conta)
        conta.saldo += valor
        conta.registrar_movimento("Depósito", valor, "Depósito em conta")

    def sacar(self, numero_conta: int, valor: float):
        conta = self.obter_conta(numero_conta)
        if valor <= 0:
            raise ValueError("Valor do saque deve ser maior que zero")
        if valor > conta.saldo:
            raise ValueError("Saldo insuficiente")
        conta.saldo -= valor
        conta.registrar_movimento("Saque", -valor, "Saque em conta")

    def transferir(self, conta_origem: int, conta_destino: int, valor: float):
        if conta_origem == conta_destino:
            raise ValueError("Contas de origem e destino não podem ser iguais")
        if valor <= 0:
            raise ValueError("Valor da transferência deve ser maior que zero")

        origem = self.obter_conta(conta_origem)
        destino = self.obter_conta(conta_destino)

        if valor > origem.saldo:
            raise ValueError("Saldo insuficiente na conta de origem")

        origem.saldo -= valor
        destino.saldo += valor

        origem.registrar_movimento("Transferência enviada", -valor,
                                   f"Transferência para conta {destino.numero}")
        destino.registrar_movimento("Transferência recebida", valor,
                                    f"Transferência da conta {origem.numero}")

    # ---------- Indicadores básicos ----------
    def total_clientes(self) -> int:
        return len(self.clientes)

    def total_contas(self) -> int:
        return len(self.contas)

    def saldo_total_banco(self) -> float:
        return sum(c.saldo for c in self.contas.values())

    def ultimos_movimentos(self, limite: int = 10) -> List[Movimento]:
        movimentos = []
        for conta in self.contas.values():
            for mov in conta.historico:
                movimentos.append((conta.numero, mov))
        movimentos.sort(key=lambda x: x[1].data_hora, reverse=True)
        return movimentos[:limite]

    # ---------- Prospecção / Projeção de Resultados ----------
    def projetar_poupanca(self, numero_conta: int, aporte_mensal: float,
                           taxa_juros_mensal: float, meses: int):
        """
        Simula a projeção do saldo futuro de uma conta aplicando
        juros compostos + aportes mensais.

        Fórmula (aproximada):
        FV = saldo_atual * (1 + i)^n + aporte * (((1 + i)^n - 1) / i)
        """
        conta = self.obter_conta(numero_conta)
        saldo_atual = conta.saldo
        i = taxa_juros_mensal / 100.0
        n = meses

        if meses <= 0:
            raise ValueError("Meses deve ser maior que zero")
        if i <= 0:
            # Sem juros: apenas soma de aportes
            saldo_futuro = saldo_atual + aporte_mensal * n
        else:
            saldo_futuro = saldo_atual * ((1 + i) ** n) + aporte_mensal * (((1 + i) ** n - 1) / i)

        total_aportado = aporte_mensal * n
        juros_ganhos = saldo_futuro - (saldo_atual + total_aportado)

        return {
            "saldo_atual": saldo_atual,
            "total_aportado": total_aportado,
            "juros_ganhos": juros_ganhos,
            "saldo_futuro": saldo_futuro
        }


# =========================
# INTERFACE GRÁFICA (TKINTER)
# =========================

class App(tk.Tk):
    def __init__(self, banco: Banco):
        super().__init__()
        self.title(f"Sistema Bancário Simulado - {banco.nome}")
        self.geometry("980x620")
        self.minsize(900, 580)

        # Cores "modernas"
        self.cor_primaria = "#1f2933"   # fundo principal
        self.cor_secundaria = "#111827" # topo
        self.cor_destaque = "#2563eb"   # botões e detalhes
        self.cor_texto = "#f9fafb"

        self.banco = banco

        self._configurar_tema()
        self._criar_layout_base()
        self._popular_dados_exemplo()
        self._atualizar_resumo()
        self._atualizar_listagem_contas()
        self._atualizar_combobox_contas()

    # ---------- Estilo e Layout ----------
    def _configurar_tema(self):
        self.configure(bg=self.cor_primaria)

        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TNotebook", background=self.cor_primaria, borderwidth=0)
        style.configure("TNotebook.Tab", background=self.cor_secundaria, foreground=self.cor_texto,
                        padding=(20, 10))
        style.map("TNotebook.Tab", background=[("selected", self.cor_destaque)])

        style.configure("Card.TFrame", background="#111827", relief="flat")
        style.configure("TLabel", background=self.cor_primaria, foreground=self.cor_texto)
        style.configure("Card.TLabel", background="#111827", foreground="#e5e7eb")
        style.configure("Muted.TLabel", background=self.cor_primaria, foreground="#9ca3af")
        style.configure("TButton", padding=6)
        style.map("TButton",
                  background=[("!disabled", self.cor_destaque),
                              ("active", "#1d4ed8")],
                  foreground=[("!disabled", "#f9fafb")])

        style.configure("Entrada.TEntry", fieldbackground="#111827", foreground="#f9fafb")

    def _criar_layout_base(self):
        # Topo
        topo = tk.Frame(self, bg=self.cor_secundaria, height=60)
        topo.pack(fill="x", side="top")

        lbl_titulo = tk.Label(
            topo,
            text=f"💳 Sistema Bancário Simulado - {self.banco.nome}",
            bg=self.cor_secundaria,
            fg=self.cor_texto,
            font=("Segoe UI", 16, "bold")
        )
        lbl_titulo.pack(side="left", padx=20, pady=10)

        lbl_sub = tk.Label(
            topo,
            text="Operações básicas + projeções de investimentos",
            bg=self.cor_secundaria,
            fg="#9ca3af",
            font=("Segoe UI", 10)
        )
        lbl_sub.pack(side="left", padx=10, pady=10)

        # Notebook (abas)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.frame_resumo = tk.Frame(self.notebook, bg=self.cor_primaria)
        self.frame_contas = tk.Frame(self.notebook, bg=self.cor_primaria)
        self.frame_operacoes = tk.Frame(self.notebook, bg=self.cor_primaria)

        self.notebook.add(self.frame_resumo, text="Visão Geral")
        self.notebook.add(self.frame_contas, text="Clientes & Contas")
        self.notebook.add(self.frame_operacoes, text="Operações & Projeções")

        self._montar_tab_resumo()
        self._montar_tab_contas()
        self._montar_tab_operacoes()

    # ---------- Aba: Visão Geral ----------
    def _montar_tab_resumo(self):
        self.frame_resumo.columnconfigure(0, weight=1)
        self.frame_resumo.columnconfigure(1, weight=1)
        self.frame_resumo.rowconfigure(1, weight=1)

        # Cards de resumo
        cards_frame = tk.Frame(self.frame_resumo, bg=self.cor_primaria)
        cards_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=4, pady=(10, 20))
        cards_frame.columnconfigure((0, 1, 2), weight=1, uniform="card")

        self.card_clientes = self._criar_card(cards_frame, "Total de Clientes", "0")
        self.card_contas = self._criar_card(cards_frame, "Total de Contas", "0")
        self.card_saldo_total = self._criar_card(cards_frame, "Saldo Total no Banco", "R$ 0,00")

        self.card_clientes.grid(row=0, column=0, padx=8, sticky="ew")
        self.card_contas.grid(row=0, column=1, padx=8, sticky="ew")
        self.card_saldo_total.grid(row=0, column=2, padx=8, sticky="ew")

        # Lista de últimos movimentos
        lbl_mov = ttk.Label(self.frame_resumo, text="Últimos movimentos", style="Muted.TLabel")
        lbl_mov.grid(row=1, column=0, sticky="w", padx=8)

        self.tree_mov = ttk.Treeview(
            self.frame_resumo,
            columns=("conta", "tipo", "valor", "descricao", "data"),
            show="headings",
            height=12
        )
        self.tree_mov.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)

        self.tree_mov.heading("conta", text="Conta")
        self.tree_mov.heading("tipo", text="Tipo")
        self.tree_mov.heading("valor", text="Valor (R$)")
        self.tree_mov.heading("descricao", text="Descrição")
        self.tree_mov.heading("data", text="Data/Hora")

        self.tree_mov.column("conta", width=80, anchor="center")
        self.tree_mov.column("tipo", width=140, anchor="w")
        self.tree_mov.column("valor", width=120, anchor="e")
        self.tree_mov.column("descricao", width=260, anchor="w")
        self.tree_mov.column("data", width=160, anchor="center")

        vsb = ttk.Scrollbar(self.frame_resumo, orient="vertical", command=self.tree_mov.yview)
        self.tree_mov.configure(yscrollcommand=vsb.set)
        vsb.grid(row=2, column=2, sticky="ns", pady=8)

    def _criar_card(self, parent, titulo: str, valor: str):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=16)
        lbl_tit = ttk.Label(frame, text=titulo, style="Card.TLabel", font=("Segoe UI", 9))
        lbl_val = ttk.Label(frame, text=valor, style="Card.TLabel", font=("Segoe UI", 16, "bold"))
        lbl_tit.pack(anchor="w")
        lbl_val.pack(anchor="w", pady=(4, 0))
        return frame

    def _atualizar_resumo(self):
        # Atualiza cards
        for widget in self.card_clientes.winfo_children():
            widget.destroy()
        for widget in self.card_contas.winfo_children():
            widget.destroy()
        for widget in self.card_saldo_total.winfo_children():
            widget.destroy()

        self.card_clientes = self._criar_card(
            self.card_clientes.master,
            "Total de Clientes",
            str(self.banco.total_clientes())
        )
        self.card_contas = self._criar_card(
            self.card_contas.master,
            "Total de Contas",
            str(self.banco.total_contas())
        )
        self.card_saldo_total = self._criar_card(
            self.card_saldo_total.master,
            "Saldo Total no Banco",
            f"R$ {self.banco.saldo_total_banco():,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        )

        # Reposicionar cards
        self.card_clientes.grid(row=0, column=0, padx=8, sticky="ew")
        self.card_contas.grid(row=0, column=1, padx=8, sticky="ew")
        self.card_saldo_total.grid(row=0, column=2, padx=8, sticky="ew")

        # Atualiza últimos movimentos
        for item in self.tree_mov.get_children():
            self.tree_mov.delete(item)

        for conta_num, mov in self.banco.ultimos_movimentos():
            valor_fmt = f"{mov.valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            data_fmt = mov.data_hora.strftime("%d/%m/%Y %H:%M")
            self.tree_mov.insert(
                "", "end",
                values=(conta_num, mov.tipo, valor_fmt, mov.descricao, data_fmt)
            )

    # ---------- Aba: Clientes & Contas ----------
    def _montar_tab_contas(self):
        self.frame_contas.columnconfigure(0, weight=1)
        self.frame_contas.columnconfigure(1, weight=2)
        self.frame_contas.rowconfigure(0, weight=1)

        # Form de cliente
        frame_cliente = ttk.Frame(self.frame_contas, style="Card.TFrame", padding=16)
        frame_cliente.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")

        ttk.Label(frame_cliente, text="Novo cliente", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))

        ttk.Label(frame_cliente, text="Nome completo", style="Card.TLabel").pack(anchor="w")
        self.entry_nome_cliente = ttk.Entry(frame_cliente, style="Entrada.TEntry")
        self.entry_nome_cliente.pack(fill="x", pady=(0, 8))

        ttk.Label(frame_cliente, text="CPF", style="Card.TLabel").pack(anchor="w")
        self.entry_cpf_cliente = ttk.Entry(frame_cliente, style="Entrada.TEntry")
        self.entry_cpf_cliente.pack(fill="x", pady=(0, 12))

        btn_add_cliente = ttk.Button(frame_cliente, text="Cadastrar cliente",
                                     command=self._acao_cadastrar_cliente)
        btn_add_cliente.pack(anchor="e")

        # Form de conta
        ttk.Separator(frame_cliente, orient="horizontal").pack(fill="x", pady=14)

        ttk.Label(frame_cliente, text="Nova conta", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))

        ttk.Label(frame_cliente, text="Cliente", style="Card.TLabel").pack(anchor="w")
        self.combo_cliente_conta = ttk.Combobox(frame_cliente, state="readonly")
        self.combo_cliente_conta.pack(fill="x", pady=(0, 8))

        ttk.Label(frame_cliente, text="Saldo inicial (R$)", style="Card.TLabel").pack(anchor="w")
        self.entry_saldo_inicial = ttk.Entry(frame_cliente, style="Entrada.TEntry")
        self.entry_saldo_inicial.insert(0, "0,00")
        self.entry_saldo_inicial.pack(fill="x", pady=(0, 12))

        btn_add_conta = ttk.Button(frame_cliente, text="Criar conta",
                                   command=self._acao_criar_conta)
        btn_add_conta.pack(anchor="e")

        # Listagem de contas
        frame_lista = ttk.Frame(self.frame_contas, style="Card.TFrame", padding=12)
        frame_lista.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")

        ttk.Label(frame_lista, text="Contas cadastradas", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        self.tree_contas = ttk.Treeview(
            frame_lista,
            columns=("numero", "cliente", "cpf", "saldo"),
            show="headings",
            height=16
        )
        self.tree_contas.pack(fill="both", expand=True, side="left")

        self.tree_contas.heading("numero", text="Conta")
        self.tree_contas.heading("cliente", text="Cliente")
        self.tree_contas.heading("cpf", text="CPF")
        self.tree_contas.heading("saldo", text="Saldo (R$)")

        self.tree_contas.column("numero", width=80, anchor="center")
        self.tree_contas.column("cliente", width=180, anchor="w")
        self.tree_contas.column("cpf", width=120, anchor="center")
        self.tree_contas.column("saldo", width=120, anchor="e")

        vsb = ttk.Scrollbar(frame_lista, orient="vertical", command=self.tree_contas.yview)
        self.tree_contas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

    def _atualizar_listagem_contas(self):
        for item in self.tree_contas.get_children():
            self.tree_contas.delete(item)

        for conta in self.banco.contas.values():
            saldo_fmt = f"{conta.saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            self.tree_contas.insert(
                "", "end",
                values=(conta.numero, conta.cliente.nome, conta.cliente.cpf, saldo_fmt)
            )

    def _atualizar_combobox_contas(self):
        contas_sorted = sorted(self.banco.contas.values(), key=lambda c: c.numero)
        valores = [f"{c.numero} - {c.cliente.nome}" for c in contas_sorted]

        for combo in [getattr(self, "combo_conta_operacao", None),
                      getattr(self, "combo_conta_destino", None),
                      getattr(self, "combo_conta_projecao", None)]:
            if combo is not None:
                combo["values"] = valores

        # Atualiza lista de clientes na criação de conta
        clientes_sorted = sorted(self.banco.clientes.values(), key=lambda c: c.nome.lower())
        valores_clientes = [f"{c.id} - {c.nome}" for c in clientes_sorted]
        self.combo_cliente_conta["values"] = valores_clientes

    # ---------- Aba: Operações & Projeções ----------
    def _montar_tab_operacoes(self):
        self.frame_operacoes.columnconfigure(0, weight=1)
        self.frame_operacoes.rowconfigure(0, weight=1)
        self.frame_operacoes.rowconfigure(1, weight=1)

        frame_ops = ttk.Frame(self.frame_operacoes, style="Card.TFrame", padding=16)
        frame_ops.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")

        ttk.Label(frame_ops, text="Operações em conta", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=4, sticky="w")

        # Conta origem para depósito/saque
        ttk.Label(frame_ops, text="Conta", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.combo_conta_operacao = ttk.Combobox(frame_ops, state="readonly", width=30)
        self.combo_conta_operacao.grid(row=2, column=0, sticky="w")

        ttk.Label(frame_ops, text="Valor (R$)", style="Card.TLabel").grid(row=1, column=1, sticky="w", pady=(8, 0))
        self.entry_valor_op = ttk.Entry(frame_ops, style="Entrada.TEntry", width=18)
        self.entry_valor_op.grid(row=2, column=1, sticky="w")

        btn_dep = ttk.Button(frame_ops, text="Depositar", command=self._acao_depositar)
        btn_saq = ttk.Button(frame_ops, text="Sacar", command=self._acao_sacar)
        btn_dep.grid(row=2, column=2, padx=4)
        btn_saq.grid(row=2, column=3, padx=4)

        # Transferência
        ttk.Separator(frame_ops, orient="horizontal").grid(row=3, column=0, columnspan=4, sticky="ew", pady=12)

        ttk.Label(frame_ops, text="Transferência entre contas", style="Card.TLabel",
                  font=("Segoe UI", 11, "bold")).grid(row=4, column=0, columnspan=4, sticky="w")

        ttk.Label(frame_ops, text="Conta origem", style="Card.TLabel").grid(row=5, column=0, sticky="w", pady=(6, 0))
        self.combo_conta_origem_transf = ttk.Combobox(frame_ops, state="readonly", width=30)
        self.combo_conta_origem_transf.grid(row=6, column=0, sticky="w")

        ttk.Label(frame_ops, text="Conta destino", style="Card.TLabel").grid(row=5, column=1, sticky="w", pady=(6, 0))
        self.combo_conta_destino = ttk.Combobox(frame_ops, state="readonly", width=30)
        self.combo_conta_destino.grid(row=6, column=1, sticky="w")

        ttk.Label(frame_ops, text="Valor (R$)", style="Card.TLabel").grid(row=5, column=2, sticky="w", pady=(6, 0))
        self.entry_valor_transf = ttk.Entry(frame_ops, style="Entrada.TEntry", width=18)
        self.entry_valor_transf.grid(row=6, column=2, sticky="w")

        btn_transf = ttk.Button(frame_ops, text="Transferir", command=self._acao_transferir)
        btn_transf.grid(row=6, column=3, padx=4)

        # ---------- Projeção ----------
        frame_proj = ttk.Frame(self.frame_operacoes, style="Card.TFrame", padding=16)
        frame_proj.grid(row=1, column=0, padx=8, pady=8, sticky="nsew")

        ttk.Label(frame_proj, text="Simulador de Poupança / Projeção de Resultados",
                  style="Card.TLabel", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=4, sticky="w")

        ttk.Label(frame_proj, text="Conta base para projeção", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.combo_conta_projecao = ttk.Combobox(frame_proj, state="readonly", width=30)
        self.combo_conta_projecao.grid(row=2, column=0, sticky="w")

        ttk.Label(frame_proj, text="Aporte mensal (R$)", style="Card.TLabel").grid(row=1, column=1, sticky="w", pady=(8, 0))
        self.entry_aporte = ttk.Entry(frame_proj, style="Entrada.TEntry", width=18)
        self.entry_aporte.insert(0, "500,00")
        self.entry_aporte.grid(row=2, column=1, sticky="w")

        ttk.Label(frame_proj, text="Taxa de juros ao mês (%)", style="Card.TLabel").grid(row=1, column=2, sticky="w", pady=(8, 0))
        self.entry_juros = ttk.Entry(frame_proj, style="Entrada.TEntry", width=18)
        self.entry_juros.insert(0, "0,8")
        self.entry_juros.grid(row=2, column=2, sticky="w")

        ttk.Label(frame_proj, text="Prazo (meses)", style="Card.TLabel").grid(row=1, column=3, sticky="w", pady=(8, 0))
        self.entry_meses = ttk.Entry(frame_proj, style="Entrada.TEntry", width=10)
        self.entry_meses.insert(0, "36")
        self.entry_meses.grid(row=2, column=3, sticky="w")

        btn_simular = ttk.Button(frame_proj, text="Simular projeção", command=self._acao_simular_projecao)
        btn_simular.grid(row=3, column=3, sticky="e", pady=(10, 0))

        # Resultado da projeção
        ttk.Separator(frame_proj, orient="horizontal").grid(row=4, column=0, columnspan=4, sticky="ew", pady=12)

        self.lbl_resultado_proj = ttk.Label(
            frame_proj,
            text="Preencha os dados e clique em 'Simular projeção'.\n"
                 "O sistema exibirá uma estimativa de saldo futuro, total aportado e juros ganhos.",
            style="Card.TLabel",
            justify="left"
        )
        self.lbl_resultado_proj.grid(row=5, column=0, columnspan=4, sticky="w")

    # ---------- Ações dos Botões ----------
    def _acao_cadastrar_cliente(self):
        nome = self.entry_nome_cliente.get().strip()
        cpf = self.entry_cpf_cliente.get().strip()

        if not nome or not cpf:
            messagebox.showwarning("Dados incompletos", "Informe nome e CPF do cliente.")
            return

        cliente = self.banco.criar_cliente(nome, cpf)
        messagebox.showinfo("Cliente cadastrado", f"Cliente {cliente.nome} cadastrado com sucesso (ID {cliente.id}).")

        self.entry_nome_cliente.delete(0, tk.END)
        self.entry_cpf_cliente.delete(0, tk.END)

        self._atualizar_combobox_contas()

    def _acao_criar_conta(self):
        cliente_sel = self.combo_cliente_conta.get()
        if not cliente_sel:
            messagebox.showwarning("Selecione um cliente", "Escolha um cliente para a nova conta.")
            return

        try:
            cliente_id = int(cliente_sel.split(" - ")[0])
        except Exception:
            messagebox.showerror("Erro", "Cliente selecionado é inválido.")
            return

        saldo_str = self.entry_saldo_inicial.get().replace(".", "").replace(",", ".")
        try:
            saldo_inicial = float(saldo_str)
        except Exception:
            messagebox.showerror("Erro", "Saldo inicial inválido.")
            return

        conta = self.banco.criar_conta(cliente_id, saldo_inicial)
        messagebox.showinfo("Conta criada", f"Conta {conta.numero} criada para {conta.cliente.nome}.")

        self.entry_saldo_inicial.delete(0, tk.END)
        self.entry_saldo_inicial.insert(0, "0,00")

        self._atualizar_listagem_contas()
        self._atualizar_combobox_contas()
        self._atualizar_resumo()

    def _obter_numero_conta_de_combo(self, combo: ttk.Combobox):
        sel = combo.get()
        if not sel:
            return None
        try:
            numero = int(sel.split(" - ")[0])
            return numero
        except Exception:
            return None

    def _acao_depositar(self):
        numero = self._obter_numero_conta_de_combo(self.combo_conta_operacao)
        if not numero:
            messagebox.showwarning("Selecione a conta", "Escolha uma conta para depositar.")
            return

        valor_str = self.entry_valor_op.get().replace(".", "").replace(",", ".")
        try:
            valor = float(valor_str)
        except Exception:
            messagebox.showerror("Erro", "Valor inválido.")
            return

        try:
            self.banco.depositar(numero, valor)
            messagebox.showinfo("Depósito efetuado", "Depósito realizado com sucesso.")
            self.entry_valor_op.delete(0, tk.END)
            self._atualizar_listagem_contas()
            self._atualizar_resumo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _acao_sacar(self):
        numero = self._obter_numero_conta_de_combo(self.combo_conta_operacao)
        if not numero:
            messagebox.showwarning("Selecione a conta", "Escolha uma conta para sacar.")
            return

        valor_str = self.entry_valor_op.get().replace(".", "").replace(",", ".")
        try:
            valor = float(valor_str)
        except Exception:
            messagebox.showerror("Erro", "Valor inválido.")
            return

        try:
            self.banco.sacar(numero, valor)
            messagebox.showinfo("Saque efetuado", "Saque realizado com sucesso.")
            self.entry_valor_op.delete(0, tk.END)
            self._atualizar_listagem_contas()
            self._atualizar_resumo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _acao_transferir(self):
        origem = self._obter_numero_conta_de_combo(self.combo_conta_origem_transf)
        destino = self._obter_numero_conta_de_combo(self.combo_conta_destino)

        if not origem or not destino:
            messagebox.showwarning("Selecione as contas", "Escolha conta de origem e destino.")
            return

        valor_str = self.entry_valor_transf.get().replace(".", "").replace(",", ".")
        try:
            valor = float(valor_str)
        except Exception:
            messagebox.showerror("Erro", "Valor inválido.")
            return

        try:
            self.banco.transferir(origem, destino, valor)
            messagebox.showinfo("Transferência efetuada", "Transferência realizada com sucesso.")
            self.entry_valor_transf.delete(0, tk.END)
            self._atualizar_listagem_contas()
            self._atualizar_resumo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _acao_simular_projecao(self):
        numero = self._obter_numero_conta_de_combo(self.combo_conta_projecao)
        if not numero:
            messagebox.showwarning("Selecione a conta", "Escolha uma conta base para a projeção.")
            return

        try:
            aporte = float(self.entry_aporte.get().replace(".", "").replace(",", "."))
            juros = float(self.entry_juros.get().replace(".", "").replace(",", "."))
            meses = int(self.entry_meses.get())
        except Exception:
            messagebox.showerror("Erro", "Verifique os valores de aporte, juros e meses.")
            return

        try:
            proj = self.banco.projetar_poupanca(numero, aporte, juros, meses)
        except Exception as e:
            messagebox.showerror("Erro na projeção", str(e))
            return

        saldo_atual = proj["saldo_atual"]
        total_aportado = proj["total_aportado"]
        juros_ganhos = proj["juros_ganhos"]
        saldo_futuro = proj["saldo_futuro"]

        def fmt(v):
            return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        texto = (
            f"📈 Projeção de resultados para {meses} meses\n\n"
            f"Saldo atual da conta: {fmt(saldo_atual)}\n"
            f"Aporte mensal: {fmt(aporte)}\n"
            f"Total aportado no período: {fmt(total_aportado)}\n"
            f"Juros estimados ganhos: {fmt(juros_ganhos)}\n"
            f"Saldo futuro projetado: {fmt(saldo_futuro)}\n\n"
            f"Observação: esta é apenas uma simulação educacional, "
            f"considerando aportes constantes e taxa de juros fixa."
        )
        self.lbl_resultado_proj.config(text=texto)

    # ---------- Dados de exemplo ----------
    def _popular_dados_exemplo(self):
        # Alguns clientes e contas para testar
        c1 = self.banco.criar_cliente("Ana Souza", "111.222.333-44")
        c2 = self.banco.criar_cliente("Bruno Lima", "555.666.777-88")
        c3 = self.banco.criar_cliente("Carlos Oliveira", "999.000.111-22")

        conta1 = self.banco.criar_conta(c1.id, 1500.00)
        conta2 = self.banco.criar_conta(c2.id, 2500.00)
        conta3 = self.banco.criar_conta(c3.id, 800.00)

        # Alguns movimentos
        self.banco.depositar(conta1.numero, 500)
        self.banco.depositar(conta2.numero, 1200)
        self.banco.sacar(conta3.numero, 200)
        self.banco.transferir(conta2.numero, conta1.numero, 300)

    # ---------- Execução ----------
def main():
    banco = Banco("Banco Do Alex Monteiro")
    app = App(banco)
    app.mainloop()


if __name__ == "__main__":
    main()
