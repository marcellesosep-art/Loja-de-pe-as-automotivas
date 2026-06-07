import customtkinter as ctk
import sqlite3

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class AplicativoAutopecas(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema de Autopeças - Controle de Estoque Pro")
        self.geometry("600x670")
        self.resizable(False, False)

        # --- TÍTULO ---
        self.titulo = ctk.CTkLabel(self, text="Gerenciador de Peças por Código", font=ctk.CTkFont(size=22, weight="bold"))
        self.titulo.pack(pady=15)

        # --- ÁREA DO CÓDIGO (BUSCA/SCANNER) ---
        self.lbl_scan = ctk.CTkLabel(self, text="PASSE O LEITOR OU DIGITE O CÓDIGO DA PEÇA:", font=ctk.CTkFont(size=12, weight="bold"))
        self.lbl_scan.pack(pady=5)
        
        self.frame_busca = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_busca.pack(pady=5)

        self.campo_codigo = ctk.CTkEntry(self.frame_busca, placeholder_text="[Bipe o código de barras]", width=280, height=40)
        self.campo_codigo.pack(side="left", padx=5)
        self.campo_codigo.bind("<Return>", lambda event: self.buscar_codigo())

        self.btn_buscar = ctk.CTkButton(self.frame_busca, text="Buscar Peça", command=self.buscar_codigo, width=110, height=40)
        self.btn_buscar.pack(side="left", padx=5)

        # --- CAMPOS DE INFORMAÇÃO DA PEÇA (BLOQUEADOS) ---
        self.campo_nome = ctk.CTkEntry(self, placeholder_text="Nome da Peça", width=400, height=35, state="disabled")
        self.campo_nome.pack(pady=8)

        self.campo_carro = ctk.CTkEntry(self, placeholder_text="Veículo Compatível", width=400, height=35, state="disabled")
        self.campo_carro.pack(pady=8)

        # --- CAMPOS DE VALORES E QUANTIDADE (EDITÁVEIS) ---
        self.lbl_preencher = ctk.CTkLabel(self, text="ALTERAR VALORES E QUANTIDADE:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#1f538d")
        self.lbl_preencher.pack(pady=10)

        # Preço de Venda
        self.lbl_preco = ctk.CTkLabel(self, text="Preço de Venda (Use ponto para centavos, ex: 150.50):", font=ctk.CTkFont(size=11))
        self.lbl_preco.pack(pady=2)
        self.campo_preco = ctk.CTkEntry(self, placeholder_text="R$ 0.00", width=400, height=35)
        self.campo_preco.pack(pady=5)

        # Quantidade em Estoque
        self.lbl_estoque = ctk.CTkLabel(self, text="Quantidade Atual em Estoque:", font=ctk.CTkFont(size=11, weight="bold"))
        self.lbl_estoque.pack(pady=2)
        self.campo_estoque = ctk.CTkEntry(self, placeholder_text="0", width=400, height=35)
        self.campo_estoque.pack(pady=5)

        # --- TEXTO DE ALERTA DE ESTOQUE BAIXO ---
        self.label_alerta_estoque = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_alerta_estoque.pack(pady=5)

        # --- BOTÃO SALVAR / ALTERAR ---
        self.botao_salvar = ctk.CTkButton(self, text="Salvar / Alterar Dados", command=self.salvar_ou_alterar, width=220, height=45, font=ctk.CTkFont(weight="bold"))
        self.botao_salvar.pack(pady=10)

        self.label_status = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=14))
        self.label_status.pack()

        self.criar_tabela_catalogo_simulada()

    def criar_tabela_catalogo_simulada(self):
        conexao = sqlite3.connect("loja_auto_pecas.db")
        cursor = conexao.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS catalogo_montadoras (
            codigo TEXT PRIMARY KEY, nome TEXT, carro TEXT
        )""")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS pecas (
            codigo TEXT PRIMARY KEY, nome TEXT, marca TEXT, carro_compativel TEXT, preco REAL, estoque INTEGER
        )""")
        cursor.execute("INSERT OR IGNORE INTO catalogo_montadoras VALUES ('78912345', 'Pastilha de Freio Dianteira', 'Fiat Palio / Uno')")
        cursor.execute("INSERT OR IGNORE INTO catalogo_montadoras VALUES ('12345678', 'Filtro de Óleo', 'Chevrolet Onix / Prisma')")
        conexao.commit()
        conexao.close()

    def buscar_codigo(self):
        codigo = self.campo_codigo.get().strip()
        if not codigo:
            self.label_status.configure(text="❌ Digite ou bipe um código primeiro!", text_color="red")
            return

        conexao = sqlite3.connect("loja_auto_pecas.db")
        cursor = conexao.cursor()
        cursor.execute("SELECT nome, carro_compativel, preco, estoque FROM pecas WHERE codigo = ?", (codigo,))
        registro_loja = cursor.fetchone()

        self.campo_nome.configure(state="normal")
        self.campo_carro.configure(state="normal")
        
        self.campo_preco.delete(0, 'end')
        self.campo_estoque.delete(0, 'end')
        
        # Reseta o alerta de estoque e a cor do campo para o padrão
        self.label_alerta_estoque.configure(text="")
        self.campo_estoque.configure(text_color=["black", "white"]) # Volta à cor padrão do tema (claro/escuro)

        if registro_loja:
            self.campo_nome.delete(0, 'end'); self.campo_nome.insert(0, registro_loja[0])
            self.campo_carro.delete(0, 'end'); self.campo_carro.insert(0, registro_loja[1])
            self.campo_preco.insert(0, f"{registro_loja[2]:.2f}")
            
            qtd_estoque = registro_loja[3]
            self.campo_estoque.insert(0, str(qtd_estoque))
            
            # ====== AQUI ACONTECE A MÁGICA DO AVISO ======
            if qtd_estoque <= 2:
                self.label_alerta_estoque.configure(text=f"⚠️ ESTOQUE CRÍTICO: Restam apenas {qtd_estoque} unidades!", text_color="red")
                self.campo_estoque.configure(text_color="red") # Deixa o número digitado vermelho
            else:
                self.label_alerta_estoque.configure(text="✅ Estoque regular.", text_color="green")
                
            self.label_status.configure(text="⚠️ Peça já cadastrada! Altere o valor/quantidade se desejar.", text_color="orange")
        else:
            cursor.execute("SELECT nome, carro FROM catalogo_montadoras WHERE codigo = ?", (codigo,))
            registro_catalogo = cursor.fetchone()
            
            if registro_catalogo:
                self.campo_nome.delete(0, 'end'); self.campo_nome.insert(0, registro_catalogo[0])
                self.campo_carro.delete(0, 'end'); self.campo_carro.insert(0, registro_catalogo[1])
                self.label_status.configure(text="✅ Encontrada no catálogo de fábrica! Defina preço e estoque.", text_color="green")
            else:
                self.campo_nome.delete(0, 'end'); self.campo_nome.insert(0, "Não cadastrado no catálogo")
                self.campo_carro.delete(0, 'end'); self.campo_carro.insert(0, "Não cadastrado no catálogo")
                self.label_status.configure(text="❌ Código totalmente novo. Preencha os dados manualmente.", text_color="red")

        self.campo_nome.configure(state="disabled")
        self.campo_carro.configure(state="disabled")
        self.campo_preco.focus()
        conexao.close()

    def salvar_ou_alterar(self):
        codigo = self.campo_codigo.get().strip()
        nome = self.campo_nome.get()
        carro = self.campo_carro.get()
        preco_texto = self.campo_preco.get().replace(",", ".")
        estoque_texto = self.campo_estoque.get()

        if not codigo or nome in ["", "Não cadastrado no catálogo"]:
            self.label_status.configure(text="❌ Busque um código válido antes de salvar.", text_color="red")
            return

        try:
            preco = float(preco_texto)
            estoque = int(estoque_texto)
        except ValueError:
            self.label_status.configure(text="❌ Digite valores numéricos válidos.", text_color="red")
            return

        conexao = sqlite3.connect("loja_auto_pecas.db")
        cursor = conexao.cursor()

        try:
            cursor.execute("""
            INSERT OR REPLACE INTO pecas (codigo, nome, marca, carro_compativel, preco, estoque)
            VALUES (?, ?, 'Original', ?, ?, ?)
            """, (codigo, nome, carro, preco, estoque))
            
            conexao.commit()
            self.label_status.configure(text=f"✅ Sucesso! Estoque atualizado para {estoque} unidades.", text_color="green")
            
            # Limpa tudo
            self.campo_codigo.delete(0, 'end')
            self.campo_nome.configure(state="normal"); self.campo_nome.delete(0, 'end'); self.campo_nome.configure(state="disabled")
            self.campo_carro.configure(state="normal"); self.campo_carro.delete(0, 'end'); self.campo_carro.configure(state="disabled")
            self.campo_preco.delete(0, 'end')
            self.campo_estoque.delete(0, 'end')
            self.campo_estoque.configure(text_color=["black", "white"])
            self.label_alerta_estoque.configure(text="")
            self.campo_codigo.focus()

        except Exception as e:
            self.label_status.configure(text=f"❌ Erro ao salvar: {e}", text_color="red")
        finally:
            conexao.close()

if __name__ == "__main__":
    app = AplicativoAutopecas()
    app.mainloop()