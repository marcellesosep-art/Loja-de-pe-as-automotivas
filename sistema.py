import sqlite3

def conectar():
    return sqlite3.connect("loja_auto_pecas.db")

def cadastrar_peca():
    print("\n--- CADASTRO DE NOVA PEÇA ---")
    codigo = input("Código da peça (ex: AC-102): ")
    nome = input("Nome da peça (ex: Pastilha de Freio): ")
    marca = input("Marca (ex: Bosch): ")
    carro = input("Carro compatível (ex: Palio 2012): ")
    preco = float(input("Preço de venda (R$): "))
    estoque = int(input("Quantidade em estoque: "))

    conexao = conectar()
    cursor = conexao.cursor()
    
    # Insere os dados digitados na tabela do banco de dados
    cursor.execute("""
    INSERT INTO pecas (codigo, nome, marca, carro_compativel, preco, estoque)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (codigo, nome, marca, carro, preco, estoque))
    
    conexao.commit()
    conexao.close()
    print("\n✅ Peça cadastrada com sucesso!")

def buscar_peca():
    print("\n--- BUSCA DE PEÇAS ---")
    termo = input("Digite o nome da peça ou o carro do cliente: ")

    conexao = conectar()
    cursor = conexao.cursor()
    
    # O "LIKE" busca por partes do texto, ex: se buscar "Palio", acha "Palio 2012"
    cursor.execute("""
    SELECT codigo, nome, marca, carro_compativel, preco, estoque 
    FROM pecas 
    WHERE nome LIKE ? OR carro_compativel LIKE ?
    """, (f"%{termo}%", f"%{termo}%"))
    
    resultados = cursor.fetchall()
    conexao.close()

    if not resultados:
        print("\n❌ Nenhuma peça encontrada para essa busca.")
    else:
        print("\n--- PEÇAS ENCONTRADAS ---")
        for peca in resultados:
            print(f"Cód: {peca[0]} | {peca[1]} ({peca[2]}) | Serve para: {peca[3]} | Preço: R${peca[4]:.2f} | Estoque: {peca[5]}")

# --- MENU PRINCIPAL DO PROGRAMA ---
while True:
    print("\n==============================")
    print(" SISTEMA DE AUTOPEÇAS v1.0")
    print("==============================")
    print("1 - Cadastrar Peça")
    print("2 - Buscar Peça")
    print("3 - Sair")
    
    opcao = input("Escolha uma opção: ")

    if opcao == "1":
        cadastrar_peca()
        
    elif opcao == "2":
        buscar_peca()
    elif opcao == "3":
        print("Fechando o sistema... Até logo!")
        break
    else:
        print("Opção inválida! Tente novamente.")